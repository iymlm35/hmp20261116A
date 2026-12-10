"""Rules file -> table action and column handling, decided deterministically (plan 5-2)."""
import csv
import fnmatch
import os
import re

import yaml

from .util import Stop, sha256_file

ACTIONS = ("data", "structure_only", "exclude")
TABLE_KEYS = {"table_action", "types_file", "type_action", "patterns", "unclassified", "bucket_over_rows"}
COLUMN_KEYS = {"omit", "auto_omit_patterns", "allow", "personal_patterns"}


class Rules:
    """Table action order: table_action -> types_file -> patterns -> unclassified.
    Column order: omit -> allow -> auto omit. Exported columns matching personal_patterns are only marked
    as personal data (exported like other data, 2026-12-10 사용자 결정)."""

    def __init__(self, table_action, types, type_action, patterns, unclassified_action, unclassified_max,
                 bucket_over_rows, omit, auto_patterns, allow, source=None, sha=None, personal_patterns=()):
        self.table_action = table_action
        self.types = types
        self.type_action = type_action
        self.patterns = patterns
        self.unclassified_action = unclassified_action
        self.unclassified_max = unclassified_max
        self.bucket_over_rows = bucket_over_rows
        self.omit = omit
        self.auto_patterns = auto_patterns
        self.auto_re = [re.compile(p) for p in auto_patterns]
        self.allow = allow
        self.personal_patterns = list(personal_patterns)
        self.personal_re = [re.compile(p) for p in self.personal_patterns]
        self.source = source
        self.sha = sha
        self.target_only_action = None  # preExport only

    def columns_rules(self):
        return {"omit": self.omit, "auto_omit_patterns": self.auto_patterns, "allow": self.allow,
                "personal_patterns": self.personal_patterns}

    def table(self, name, rows):
        """-> (action, how) where how is 'table_action'|'list'|'pattern'|'unclassified'|'manifest'|'target_only'."""
        if name in self.table_action:
            return self.table_action[name], "table_action"
        if name in self.types:
            typ = self.types[name]
            if typ not in self.type_action:
                raise Stop(f"규칙 파일 type_action 에 유형 {typ} 이 없음 (표 {name})")
            return self.type_action[typ], "list"
        for pats, typ in self.patterns:
            if any(fnmatch.fnmatchcase(name, p) for p in pats):
                if typ not in self.type_action:
                    raise Stop(f"규칙 파일 type_action 에 유형 {typ} 이 없음 (패턴)")
                return self.type_action[typ], "pattern"
        if self.target_only_action:
            return self.target_only_action, "target_only"
        if rows > self.unclassified_max:
            return "structure_only", "unclassified"
        return self.unclassified_action, "unclassified"

    def column(self, table, col):
        """-> 'omit' | 'auto' | 'keep'."""
        key = f"{table}.{col}"
        if any(fnmatch.fnmatchcase(key, p) for p in self.omit):
            return "omit"
        if any(fnmatch.fnmatchcase(key, p) for p in self.allow):
            return "keep"
        if any(r.search(col) for r in self.auto_re):
            return "auto"
        return "keep"

    def personal(self, col):
        """Marked as personal data (still exported)."""
        return any(r.search(col) for r in self.personal_re)


def load(path):
    if not os.path.isfile(path):
        raise Stop(f"규칙 파일 없음: {path}")
    with open(path, "r", encoding="utf-8-sig") as f:
        raw = yaml.safe_load(f) or {}
    bad = [k for k in raw if k not in ("tables", "columns")]
    tables = raw.get("tables") or {}
    columns = raw.get("columns") or {}
    if "hash" in columns:
        raise Stop("규칙 파일에 columns.hash 가 있음 — 값을 해시로 바꾸는 처리는 없음(omit·structure_only 만, §3-3). "
                   "hash 를 지우고 그 칸을 omit 이나 allow 로 정하세요")
    bad += ["tables." + k for k in tables if k not in TABLE_KEYS]
    bad += ["columns." + k for k in columns if k not in COLUMN_KEYS]
    if bad:
        raise Stop("규칙 파일의 모르는 키: " + ", ".join(bad))
    base = os.path.dirname(os.path.abspath(path))
    types = {}
    tf = tables.get("types_file")
    if tf:
        tfp = tf if os.path.isabs(tf) else os.path.join(base, tf)
        if not os.path.isfile(tfp):
            raise Stop(f"types_file 없음: {tfp}")
        with open(tfp, "r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                types[row["table"]] = row["type_code"]
    type_action = tables.get("type_action") or {}
    table_action = tables.get("table_action") or {}
    for k, v in list(type_action.items()) + list(table_action.items()):
        if v not in ACTIONS:
            raise Stop(f"규칙 파일의 처리 값이 틀림: {k}: {v} (data · structure_only · exclude)")
    patterns = []
    for p in tables.get("patterns") or []:
        m = p.get("match")
        patterns.append((m if isinstance(m, list) else [m], p.get("type")))
    unc = tables.get("unclassified") or {}
    for key in ("auto_omit_patterns", "personal_patterns"):
        for p in columns.get(key) or []:
            try:
                re.compile(p)
            except re.error as e:
                raise Stop(f"{key} 정규식 오류: {p} — {e}")
    rules = Rules(table_action=table_action, types=types, type_action=type_action, patterns=patterns,
                  unclassified_action=unc.get("action", "data"), unclassified_max=int(unc.get("max_rows", 50000)),
                  bucket_over_rows=int(tables.get("bucket_over_rows", 50000)),
                  omit=list(columns.get("omit") or []), auto_patterns=list(columns.get("auto_omit_patterns") or []),
                  allow=list(columns.get("allow") or []), source=os.path.abspath(path), sha=sha256_file(path),
                  personal_patterns=list(columns.get("personal_patterns") or []))
    return rules


def from_manifest(manifest, drop_target_only):
    """preExport rules: the manifest handling of the export being imported (plan 6-2)."""
    tables = {n: t["action"] for n, t in manifest["tables"].items()}
    cr = manifest["columns_rules"]
    r = Rules(table_action=tables, types={}, type_action={}, patterns=[], unclassified_action="data",
              unclassified_max=10 ** 18, bucket_over_rows=manifest["bucket_over_rows"], omit=cr["omit"],
              auto_patterns=cr["auto_omit_patterns"], allow=cr["allow"], source="manifest", sha=None,
              personal_patterns=cr.get("personal_patterns", []))
    r.target_only_action = "data" if drop_target_only else "structure_only"
    return r
