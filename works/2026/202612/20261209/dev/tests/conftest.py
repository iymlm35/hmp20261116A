"""Shared helpers for the integration tests (plan 9-1).

Connection info and schema names come ONLY from the test settings JSON in tests/conf
(source = export_src.json, target = export_tgt.json / import_tgt.json); nothing here fixes a schema name.
Passwords come from those files (provider json, secret.password; provider env is also accepted),
so tests/conf must be readable only by the tester."""
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

DEV = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, DEV)

from hmpdb import config  # noqa: E402
from hmpdb.conn import Conn  # noqa: E402
from hmpdb import secrets  # noqa: E402

CONF = os.path.join(DEV, "tests", "conf")
RUN = os.path.join(DEV, "_run")


def conf(name):
    return os.path.join(CONF, name)


def need_secret():
    for n in ("export_src.json", "export_tgt.json", "import_tgt.json"):
        s = json.load(open(conf(n), encoding="utf-8"))["secret"]
        if s.get("provider") == "json" and not s.get("password"):
            pytest.skip(f"{n} 에 secret.password 없음 — DB 시험 건너뜀")
        if s.get("provider") == "env" and not os.environ.get(s.get("ref") or ""):
            pytest.skip(f"{n}: 환경변수 {s.get('ref')} 없음 — DB 시험 건너뜀")


def load(name, cmd, **kw):
    return config.load(conf(name), cmd, **kw)


WRITTEN = []


@pytest.fixture(scope="session", autouse=True)
def _remove_variant_confs():
    """Variant settings files written by the tests are removed when the session ends."""
    yield
    for p in WRITTEN:
        if os.path.exists(p):
            os.remove(p)


def rules_text():
    """Text of the rules file named by export_src.json, with types_file made absolute (for variant copies in tests/conf)."""
    p = load("export_src.json", "export").rules
    src = open(p, encoding="utf-8").read()

    def fix(m):
        v = m.group(2).split("#")[0].strip().strip("\"'")
        return m.group(1) + json.dumps(os.path.normpath(os.path.join(os.path.dirname(p), v)))
    src, k = re.subn(r"(?m)^(\s*types_file:\s*)(\S.*)$", fix, src)
    assert k == 1, "규칙 파일에서 types_file 을 찾지 못함"
    return src


def write_conf(name, base, **changes):
    """Write a variant of a test settings file (changes: dotted keys; None deletes)."""
    raw = json.load(open(conf(base), encoding="utf-8"))
    for k, v in changes.items():
        d = raw
        parts = k.split(".")
        for p in parts[:-1]:
            d = d.setdefault(p, {})
        if v is None:
            d.pop(parts[-1], None)
        else:
            d[parts[-1]] = v
    path = conf(name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(raw, f, ensure_ascii=False, indent=2)
    WRITTEN.append(path)
    return path


def cli(args, stdin=None, cwd=None, timeout=3600):
    """Run `python -m hmpdb ...`; stdin None = no standard input (DEVNULL)."""
    env = dict(os.environ, PYTHONPATH=DEV, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, "-m", "hmpdb"] + args, cwd=cwd or DEV, env=env, timeout=timeout,
                       input=stdin.encode("utf-8") if stdin is not None else None,
                       stdin=subprocess.DEVNULL if stdin is None else None,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def answers(*vals):
    it = iter(vals)
    return lambda prompt: next(it, "")


def fingerprint(cfg):
    """Read-only fingerprint of the target schema: object definitions, rows, next values."""
    c = Conn(cfg, secrets.get_password(cfg), readonly=True)
    try:
        s = cfg.schema
        fp = {
            "objects": c.query("SELECT o.type, o.name, CONVERT(varchar(30), o.modify_date, 126) FROM sys.objects o"
                               " WHERE o.schema_id = SCHEMA_ID(%s) ORDER BY o.name", (s,)),
            "rows": c.query("SELECT t.name, SUM(p.rows) FROM sys.tables t JOIN sys.partitions p ON p.object_id = t.object_id"
                            " AND p.index_id IN (0, 1) WHERE t.schema_id = SCHEMA_ID(%s) GROUP BY t.name ORDER BY t.name", (s,)),
            "seq": c.query("SELECT name, CAST(current_value AS bigint) FROM sys.sequences WHERE schema_id = SCHEMA_ID(%s)"
                           " ORDER BY name", (s,)),
            "xp": c.query("SELECT COUNT(*) FROM sys.extended_properties ep JOIN sys.tables t ON t.object_id = ep.major_id"
                          " WHERE ep.class = 1 AND t.schema_id = SCHEMA_ID(%s)", (s,)),
        }
        return fp
    finally:
        c.close()


def fp_diff(a, b):
    """Differences between two fingerprints; row counts of log-like tables may move with app activity,
    so rows are reported separately from object definitions."""
    out = {}
    for k in a:
        if a[k] != b[k]:
            sa, sb = set(map(tuple, a[k])), set(map(tuple, b[k]))
            out[k] = {"before_only": sorted(sa - sb)[:20], "after_only": sorted(sb - sa)[:20]}
    return out


def copy_export(src, dst):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    return dst
