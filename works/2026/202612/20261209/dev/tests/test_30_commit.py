"""T2 (the only COMMIT of the tests) · T21 (1) · T9 (plan 9-1).

Runs only when the environment variable HMPDB_T2_COMMIT equals the target database name of
tests/conf/import_tgt.json, so it never commits by accident. Needs _run/src_export (source export) and
_run/tgt_before (target export taken before any import). Schema names come only from the settings."""
import glob
import json
import os
import shutil
import threading
import time

import pytest

from conftest import RUN, cli, conf, load, need_secret, write_conf
from hmpdb import secrets
from hmpdb.conn import Conn
from hmpdb.util import qn, read_json, read_sql

SRC_EXPORT = os.path.join(RUN, "src_export")
TGT_BEFORE = os.path.join(RUN, "tgt_before")
TGT_AFTER = os.path.join(RUN, "tgt_after_t2")
# not comparable by BINARY_CHECKSUM, or rewritten on every insert (rowversion)
NO_CHECKSUM = {"text", "ntext", "image", "xml", "geography", "geometry", "hierarchyid", "sql_variant", "timestamp"}


def _conn(cfg):
    return Conn(cfg, secrets.get_password(cfg), readonly=True)


def _columns(c, s):
    out = {}
    for t, col, typ in c.query("SELECT t.name, c.name, ty.name FROM sys.tables t JOIN sys.columns c ON c.object_id = t.object_id"
                               " JOIN sys.types ty ON ty.user_type_id = c.user_type_id WHERE t.schema_id = SCHEMA_ID(%s)"
                               " ORDER BY t.name, c.column_id", (s,)):
        out.setdefault(t, []).append((col, typ))
    return out


def _kept_tables(m, cols):
    """Tables the import must leave as they are: structure_only / exclude in the export, and target-only tables.
    Compared on the columns the import keeps (target columns that the export also has)."""
    plan = {}
    for t, tc in cols.items():
        info = m["tables"].get(t)
        if info and info["action"] == "data":
            continue
        keep = set(info.get("columns", [])) | set(info.get("omit", [])) | set(info.get("auto_omit", [])) \
            if info and info["action"] == "structure_only" else {c for c, _ in tc}
        plan[t] = [c for c, typ in tc if c in keep and typ not in NO_CHECKSUM]
    return plan


def _snapshot(cfg, m, plan=None):
    s = cfg.schema
    c = _conn(cfg)
    try:
        cols = _columns(c, s)
        plan = plan or _kept_tables(m, cols)
        rows = {}
        for t, cl in sorted(plan.items()):
            if t not in cols:
                rows[t] = None
                continue
            ck = f"CHECKSUM_AGG(BINARY_CHECKSUM({', '.join(qn(x) for x in cl)}))" if cl else "0"
            rows[t] = tuple(c.query(f"SELECT COUNT_BIG(*), {ck} FROM {qn(s)}.{qn(t)} WITH (NOLOCK)")[0])
        omit = {}
        for t, info in sorted(m["tables"].items()):
            if info["action"] != "data" or t not in cols or not info.get("pk"):
                continue
            have = {x for x, _ in cols[t]}
            hid = [x for x in info.get("omit", []) + info.get("auto_omit", []) if x in have]
            pk = [p for p, _ in info["pk"]]
            if not hid or any(p not in have for p in pk):
                continue
            omit[t] = {tuple(r[:len(pk)]): tuple(r[len(pk):]) for r in
                       c.query(f"SELECT {', '.join(qn(x) for x in pk + hid)} FROM {qn(s)}.{qn(t)}")}
        return {"plan": plan, "rows": rows, "omit": omit, "cols": cols, "defs": _defs(c, s, m, cols)}
    finally:
        c.close()


def _defs(c, s, m, cols):
    """Definitions of exclude / target-only tables (the import only detaches and re-adds their FKs):
    columns, indexes, CHECKs and FKs. Names of system-named constraints are left out."""
    own = {t for t in cols if t not in m["tables"] or m["tables"][t]["action"] == "exclude"}
    out = {t: [] for t in own}
    q = [
        ("col", "SELECT t.name, c.column_id, c.name, TYPE_NAME(c.user_type_id), c.max_length, c.precision, c.scale,"
                " c.is_nullable, c.is_identity FROM sys.columns c JOIN sys.tables t ON t.object_id = c.object_id"
                " WHERE t.schema_id = SCHEMA_ID(%s)"),
        ("idx", "SELECT t.name, i.name, i.type, i.is_unique, i.is_primary_key, i.is_disabled FROM sys.indexes i"
                " JOIN sys.tables t ON t.object_id = i.object_id WHERE t.schema_id = SCHEMA_ID(%s) AND i.type > 0"),
        ("chk", "SELECT t.name, CASE WHEN k.is_system_named = 1 THEN NULL ELSE k.name END, k.definition, k.is_disabled,"
                " k.is_not_trusted FROM sys.check_constraints k JOIN sys.tables t ON t.object_id = k.parent_object_id"
                " WHERE t.schema_id = SCHEMA_ID(%s)"),
        ("fk", "SELECT OBJECT_NAME(fk.parent_object_id), CASE WHEN fk.is_system_named = 1 THEN NULL ELSE fk.name END,"
               " OBJECT_SCHEMA_NAME(fk.referenced_object_id), OBJECT_NAME(fk.referenced_object_id), fk.is_disabled,"
               " fk.is_not_trusted, fk.delete_referential_action, fk.update_referential_action,"
               " (SELECT STRING_AGG(COL_NAME(fc.parent_object_id, fc.parent_column_id) + '>' +"
               "  COL_NAME(fc.referenced_object_id, fc.referenced_column_id), ',') WITHIN GROUP (ORDER BY fc.constraint_column_id)"
               "  FROM sys.foreign_key_columns fc WHERE fc.constraint_object_id = fk.object_id)"
               " FROM sys.foreign_keys fk WHERE fk.schema_id = SCHEMA_ID(%s)"),
    ]
    for kind, sql in q:
        for r in c.query(sql, (s,)):
            if r[0] in own:
                out[r[0]].append((kind,) + tuple(r[1:]))
    return {t: sorted(v, key=repr) for t, v in out.items()}


class _Watch:
    """T9: polls data/log space used and tempdb size from a second read-only connection."""

    def __init__(self, cfg):
        self.cfg, self.stop, self.samples = cfg, threading.Event(), []
        self.t = threading.Thread(target=self.run, daemon=True)

    def sample(self, c):
        f = {typ: (sz, used) for typ, sz, used in c.query(
            "SELECT type, SUM(CAST(size AS bigint)) * 8192, SUM(CAST(FILEPROPERTY(name, 'SpaceUsed') AS bigint)) * 8192"
            " FROM sys.database_files WHERE type IN (0, 1) GROUP BY type")}
        tmp = c.query("SELECT SUM(CAST(size AS bigint)) * 8192 FROM tempdb.sys.database_files")[0][0]
        return {"t": time.time(), "data_size": f[0][0], "data_used": f[0][1], "log_size": f[1][0], "log_used": f[1][1],
                "tempdb_size": tmp}

    def run(self):
        c = _conn(self.cfg)
        try:
            while True:
                self.samples.append(self.sample(c))
                if self.stop.wait(10):
                    break
        finally:
            c.close()


def _mb(b):
    return round(b / 1048576, 1)


def _folder_size(p):
    return sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(p) for f in fs)


def _files(p, top):
    a = os.path.join(p, top)
    return {os.path.relpath(os.path.join(r, f), a).replace(os.sep, "/"): os.path.join(r, f)
            for r, _, fs in os.walk(a) for f in fs}


def _owner(rel):
    """Object name a schema/ or data/ file belongs to: data/<table>/<bucket>.sql -> table, else the file stem."""
    parts = rel.split("/")
    if parts[0] == "data" and len(parts) > 2:
        return parts[1]
    return parts[-1][:-4] if parts[-1].endswith(".sql") else parts[-1]


@pytest.fixture(scope="module")
def t2():
    need_secret()
    cfg = load("import_tgt.json", "import")
    if os.environ.get("HMPDB_T2_COMMIT") != cfg.database:
        pytest.skip(f"T2 는 대상을 바꾸는 COMMIT — HMPDB_T2_COMMIT={cfg.database} 일 때만 실행")
    for p in (SRC_EXPORT, TGT_BEFORE):
        assert os.path.isfile(os.path.join(p, "manifest.json")), p
    m = read_json(os.path.join(SRC_EXPORT, "manifest.json"))
    before = _snapshot(cfg, m)
    pre_before = set(os.listdir(cfg.pre_export)) if os.path.isdir(cfg.pre_export) else set()
    reports_before = set(glob.glob(os.path.join(cfg.report_path, "*.json")))
    w = _Watch(cfg)
    c = _conn(cfg)
    try:
        start = w.sample(c)
    finally:
        c.close()
    w.t.start()
    t0 = time.time()
    # relative path / reportPath in the settings, run from another current folder (RUN)
    code, out = cli(["import", "--config", conf("import_tgt.json")], stdin=f"{cfg.database}\ny\n", cwd=RUN, timeout=7200)
    took = time.time() - t0
    w.stop.set()
    w.t.join(60)
    c = _conn(cfg)
    try:
        end = w.sample(c)
    finally:
        c.close()
    rep = sorted(set(glob.glob(os.path.join(cfg.report_path, "import_*.json"))) - reports_before)
    assert len(rep) == 1, (rep, out[-3000:])
    js = read_json(rep[0])
    md = open(rep[0][:-5] + ".md", encoding="utf-8-sig").read()
    after = _snapshot(cfg, m, before["plan"])
    yield {"cfg": cfg, "m": m, "code": code, "out": out, "js": js, "md": md, "before": before, "after": after,
           "pre_before": pre_before, "watch": w.samples, "start": start, "end": end, "took": took}
    shutil.rmtree(TGT_AFTER, ignore_errors=True)


def test_t2_commit(t2):
    out, js = t2["out"], t2["js"]
    assert "COMMIT" in out and "ROLLBACK" not in out, out[-3000:]
    assert t2["code"] == 1 and js["exit_code"] == 1, out[-3000:]
    assert js["sections"]["답"] == "y" and js["sections"]["대상 DB 이름 입력"] == t2["cfg"].database
    assert not js.get("mismatch"), js.get("mismatch")
    assert js["rule_kinds"] and js["rule"], "규칙상 차이가 종류별 건수·목록으로 나와야 함"
    assert "오류 111" not in out and not js.get("errors")
    assert "dropped_xprops" in js  # removed target xprops are listed (may be empty)


def test_t2_verify_same(t2):
    cfg = t2["cfg"]
    before = set(glob.glob(os.path.join(cfg.report_path, "verify_*.json")))
    code, out = cli(["verify", "--config", conf("import_tgt.json")], cwd=RUN)
    new = sorted(set(glob.glob(os.path.join(cfg.report_path, "verify_*.json"))) - before)
    assert len(new) == 1, out[-2000:]
    v = read_json(new[0])
    assert code == t2["code"] == 1 and not v.get("mismatch"), out[-3000:]
    assert v["rule_kinds"] == t2["js"]["rule_kinds"], (v["rule_kinds"], t2["js"]["rule_kinds"])


def test_t2_kept_as_before(t2):
    b, a = t2["before"], t2["after"]
    bad = {t: (b["rows"][t], a["rows"].get(t)) for t in b["rows"] if b["rows"][t] != a["rows"].get(t)}
    assert not bad, f"structure_only·exclude·대상 고유 표의 행이 바뀜: {dict(list(bad.items())[:20])}"
    diff = []
    for t, rows in b["omit"].items():
        now = a["omit"].get(t, {})
        diff += [(t, k) for k, v in rows.items() if k in now and now[k] != v]
    assert not diff, f"PK 가 맞는 행의 omit 칸 값이 바뀜: {diff[:20]}"
    dd = sorted(t for t in set(b["defs"]) | set(a["defs"]) if b["defs"].get(t) != a["defs"].get(t))
    assert not dd, f"exclude·대상 고유 표의 정의(칸·인덱스·CHECK·FK)가 바뀜: {dd[:20]}"


def test_t2_modules_xprops_columns(t2):
    cfg, m = t2["cfg"], t2["m"]
    c = _conn(cfg)
    try:
        mods = {n: (bool(an), bool(qi)) for n, an, qi in c.query(
            "SELECT o.name, sm.uses_ansi_nulls, sm.uses_quoted_identifier FROM sys.sql_modules sm"
            " JOIN sys.objects o ON o.object_id = sm.object_id WHERE o.schema_id = SCHEMA_ID(%s)", (cfg.schema,))}
        xr = c.query("SELECT t.name, ep.minor_id FROM sys.extended_properties ep JOIN sys.tables t ON t.object_id = ep.major_id"
                     " WHERE ep.class = 1 AND t.schema_id = SCHEMA_ID(%s)", (cfg.schema,))
    finally:
        c.close()
    bad = {n: (mods.get(n), (mm["ansi_nulls"], mm["quoted_identifier"])) for n, mm in m["modules"].items()
           if mods.get(n) != (mm["ansi_nulls"], mm["quoted_identifier"])}
    assert not bad, bad
    scope = {n for n, t in m["tables"].items() if t["action"] != "exclude"}
    got = (sum(1 for t, mi in xr if t in scope and mi == 0), sum(1 for t, mi in xr if t in scope and mi > 0))
    lines = [x for x in read_sql(os.path.join(SRC_EXPORT, "schema", "extended_properties.sql")).split("\r\n")
             if "sp_addextendedproperty" in x]
    want = (sum("@level2type" not in x for x in lines), sum("@level2type" in x for x in lines))
    assert sum(want) == m["counts"]["xprop"] and got == want, (got, want)
    cols = t2["after"]["cols"]
    order = {t: [x for x, _ in cols.get(t, []) if x in info["columns"]] for t, info in m["tables"].items()
             if info["action"] != "exclude"}
    wrong = [t for t, o in order.items() if o != m["tables"][t]["columns"]]
    assert not wrong, f"칸 순서가 원본과 다름: {wrong[:20]}"


def test_t2_reexport_same(t2):
    write_conf("tgt_after_t2.json", "export_tgt.json", path="../../_run/tgt_after_t2")
    shutil.rmtree(TGT_AFTER, ignore_errors=True)
    code, text = cli(["export", "--config", conf("tgt_after_t2.json")])
    assert code in (0, 1), text[-2000:]
    src = t2["m"]
    aft = read_json(os.path.join(TGT_AFTER, "manifest.json"))
    bef = read_json(os.path.join(TGT_BEFORE, "manifest.json"))
    src_names = set(src["tables"]) | set(src["modules"]) | set(src["sequences"]) | set(src["types"])
    diffs = []
    for top in ("schema", "data"):
        fa, fb = _files(SRC_EXPORT, top), _files(TGT_AFTER, top)
        diffs += [f"{top}/{x} (원본에만)" for x in sorted(set(fa) - set(fb))]
        diffs += [f"{top}/{x} (대상에만 · 원본 객체)" for x in sorted(set(fb) - set(fa)) if _owner(f"{top}/{x}") in src_names]
        diffs += [f"{top}/{x}" for x in sorted(set(fa) & set(fb))
                  if open(fa[x], "rb").read() != open(fb[x], "rb").read()]
    assert not diffs, diffs[:30]
    # kept as is (plan 6-1 (8): only recreated tables are reseeded): structure_only with the same table file
    kept = {n for n, t in src["tables"].items() if t["action"] == "structure_only" and n in bef["tables"]
            and bef["files"].get(t["file"]) == src["files"][t["file"]]}
    low = []
    for kind in ("sequences", "identity"):
        for n, s in src[kind].items():
            a = aft[kind].get(n)
            b = bef[kind].get(n)
            if kind == "identity" and n in kept:
                bad = a is None or (b is not None and a["next"] != b["next"])
            else:
                bad = a is None or a["next"] < s["next"] or (b is not None and a["next"] < b["next"])
            if bad:
                low.append((kind, n, s["next"], b and b["next"], a and a["next"]))
    assert not low, f"다음 값이 원본·import 전 대상보다 작음: {low[:20]}"
    # target-only objects are as before
    changed = []
    for kind in ("modules", "sequences", "tables"):
        for n in set(bef[kind]) - set(src[kind]):
            x, y = bef[kind][n], aft[kind].get(n)
            if y is None or {k: v for k, v in x.items() if k != "rows"} != {k: v for k, v in y.items() if k != "rows"}:
                changed.append((kind, n))
    assert not changed, changed[:20]


def test_t21_preexport_folder(t2):
    cfg, out, md, js = t2["cfg"], t2["out"], t2["md"], t2["js"]
    new = sorted(set(os.listdir(cfg.pre_export)) - t2["pre_before"])
    assert len(new) == 1 and new[0].startswith(f"{cfg.database}_{cfg.schema}_"), new
    folder = os.path.join(cfg.pre_export, new[0])
    assert folder in out and folder in md and js["sections"]["preExport 폴더"] == folder
    assert "되돌려지지 않는 것" in md
    p = read_json(os.path.join(folder, "manifest.json"))
    assert p["status"] == "ok", p.get("failure")
    m = t2["m"]
    cols = t2["before"]["cols"]
    wrong = []
    on_disk = set(_files(folder, "data"))
    listed = {f[len("data/"):] for info in p["tables"].values() if info["action"] == "data" for f in info.get("files", [])}
    if on_disk != listed:
        wrong.append(("data 파일이 manifest 와 다름", sorted(on_disk ^ listed)[:10]))
    for n, info in p["tables"].items():
        src = m["tables"].get(n)
        want = (src["action"] if src else ("data" if cfg.drop_target_only else "structure_only"))
        if info["action"] != want:
            wrong.append((n, info["action"], want))
        if info["action"] != "data":
            continue
        have = {x for x, _ in cols.get(n, [])}
        hid = {x for x in (src or {}).get("omit", []) + (src or {}).get("auto_omit", []) if x in have}
        head = "(" + ", ".join(qn(x) for x in info["columns"]) + ") VALUES ("
        for rel in info.get("files", []):
            first = next((ln for ln in read_sql(os.path.join(folder, rel.replace("/", os.sep))).split("\r\n")
                          if ln.startswith("INSERT INTO ")), None)
            if first is None:
                continue
            cl = first[:first.index(") VALUES (") + len(") VALUES (")]
            if not cl.endswith(head) or any(qn(x) in cl for x in hid):
                wrong.append((n, rel, "INSERT 칸 목록이 manifest 와 다르거나 omit 칸이 있음"))
    assert not wrong, wrong[:20]


def test_t9_measure(t2):
    """Records T9 numbers (no pass/fail threshold): written to _run/reports/t9_*.json and printed."""
    cfg, w, s, e = t2["cfg"], t2["watch"], t2["start"], t2["end"]
    src_rep = sorted(glob.glob(os.path.join(SRC_EXPORT, "report", "export_*.json")))[-1]
    size = sum(os.path.getsize(os.path.join(SRC_EXPORT, f.replace("/", os.sep))) for f in t2["m"]["files"])
    res = {
        "1434 export 시간": read_json(src_rep)["sections"].get("export 시간"),
        "export 폴더 크기 MB": _mb(_folder_size(SRC_EXPORT)),
        "import 파일 크기 MB(확인 메시지)": _mb(size),
        "import 전체 시간 초": round(t2["took"]),
        "import 보고서 시간": t2["js"]["sections"].get("import 시간"),
        "로그 사용량 MB(시작 · 최대 · 끝)": [_mb(s["log_used"]), _mb(max(x["log_used"] for x in w + [e])), _mb(e["log_used"])],
        "로그 파일 크기 MB(시작 · 끝)": [_mb(s["log_size"]), _mb(e["log_size"])],
        "데이터 사용량 MB(시작 · 최대 · 끝)": [_mb(s["data_used"]), _mb(max(x["data_used"] for x in w + [e])), _mb(e["data_used"])],
        "데이터 파일 크기 MB(시작 · 끝)": [_mb(s["data_size"]), _mb(e["data_size"])],
        "tempdb 크기 MB(시작 · 최대 · 끝)": [_mb(s["tempdb_size"]), _mb(max(x["tempdb_size"] for x in w + [e])),
                                       _mb(e["tempdb_size"])],
        "표본 수(10초 간격)": len(w),
    }
    path = os.path.join(cfg.report_path, f"t9_{time.strftime('%Y%m%d-%H%M%S')}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    assert len(w) > 0
