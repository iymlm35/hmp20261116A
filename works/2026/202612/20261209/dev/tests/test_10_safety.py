"""T6 safety · T19 settings checks · T15 dependency order · T7 sensitive columns · T17 (2) export permission error.
None of these writes to the target."""
import json
import os
import re
import shutil

import pytest

from conftest import RUN, WRITTEN, cli, conf, load, need_secret, rules_text, write_conf
from hmpdb import exporter, verify
from hmpdb.conn import Conn
from hmpdb.hooks import Hooks
from hmpdb import secrets
from hmpdb.sqltext import check_select_only
from hmpdb.util import Stop, qn, read_json

SRC_EXPORT = os.path.join(RUN, "src_export")


@pytest.fixture(scope="module", autouse=True)
def _env():
    need_secret()
    assert os.path.isfile(os.path.join(SRC_EXPORT, "manifest.json")), "먼저 원본 export(_run/src_export)가 있어야 함"


def test_t6_wrong_port_stops():
    write_conf("t6_1433.json", "export_src.json", **{"db.port": 1433, "path": "../../_run/t6_1433"})
    code, out = cli(["export", "--config", conf("t6_1433.json")])
    assert code == 2
    assert ("대상 확인 실패" in out) or ("접속 실패" in out), out
    assert not os.path.exists(os.path.join(RUN, "t6_1433", "data"))


def test_t6_no_allow_write_stops():
    write_conf("t6_noallow.json", "import_tgt.json", **{"import.allowWrite": None})
    code, out = cli(["import", "--config", conf("t6_noallow.json")])
    assert code == 2 and "쓰기 대상 아님" in out, out


def test_t6_readonly_connection_refuses_update():
    cfg = load("export_src.json", "export")
    c = Conn(cfg, secrets.get_password(cfg), readonly=True)
    try:
        for bad in ("UPDATE " + qn(cfg.schema) + ".[x] SET a = 1", "DELETE FROM " + qn(cfg.schema) + ".[x]"):
            with pytest.raises(Stop):
                c.query(bad)
        assert c.sent == []  # refused before sending
    finally:
        c.close()


def test_t19_unknown_key_stops():
    write_conf("t19_1.json", "import_tgt.json", **{"import.keepRow": []})
    code, out = cli(["import", "--config", conf("t19_1.json")])
    assert code == 2 and "import.keepRow" in out and "모르는 설정 키" in out, out


def test_t19_missing_expect_server_stops():
    write_conf("t19_2.json", "import_tgt.json", **{"db.expectServer": None})
    code, out = cli(["import", "--config", conf("t19_2.json")])
    assert code == 2 and "db.expectServer" in out, out


def test_t19_keeprows_on_table_without_pk_stops():
    m = read_json(os.path.join(SRC_EXPORT, "manifest.json"))
    nopk = sorted(n for n, t in m["tables"].items() if t["action"] == "data" and not t.get("pk"))
    assert nopk, "PK 없는 data 표가 없음"
    write_conf("t19_4.json", "import_tgt.json", **{"import.keepRows": [{"table": nopk[0], "where": "1 = 1"}],
                                                   "import.preExport": None})
    code, out = cli(["import", "--config", conf("t19_4.json")])
    assert code == 2 and "keepRows" in out and nopk[0] in out, out
    assert "대상 DB 이름" not in out  # stopped at (2), before any confirmation or write


def test_t19_hash_rule_stops():
    src = rules_text()
    src = src.replace("columns:\n", "columns:\n  hash: [\"member.phone\"]\n", 1)
    with open(conf("t19_hash.rules.yml"), "w", encoding="utf-8") as f:
        f.write(src)
    WRITTEN.append(conf("t19_hash.rules.yml"))
    shutil.rmtree(os.path.join(RUN, "t19_hash"), ignore_errors=True)
    write_conf("t19_5.json", "export_src.json", path="../../_run/t19_hash", rules="t19_hash.rules.yml")
    code, out = cli(["export", "--config", conf("t19_5.json")])
    assert code == 2 and "columns.hash" in out, out
    assert not os.path.exists(os.path.join(RUN, "t19_hash", "data"))


def test_t19_relative_paths_from_other_folder():
    """export settings with relative path/rules run from another current folder (import side: T2)."""
    other = os.path.join(RUN, "t19_cwd")
    shutil.rmtree(other, ignore_errors=True)
    os.makedirs(other)
    shutil.rmtree(os.path.join(RUN, "t19_export"), ignore_errors=True)
    write_conf("t19_3.json", "export_src.json", path="../../_run/t19_export")
    code, out = cli(["export", "--config", conf("t19_3.json")], cwd=other)
    assert code in (0, 1), out
    expect = os.path.normpath(os.path.join(RUN, "t19_export"))
    assert f"export 폴더: {expect}" in out
    assert os.listdir(other) == []
    rep = [f for f in os.listdir(os.path.join(expect, "report")) if f.endswith(".md")]
    assert rep and expect in open(os.path.join(expect, "report", rep[-1]), encoding="utf-8-sig").read()


def test_t15_dependency_order():
    m = read_json(os.path.join(SRC_EXPORT, "manifest.json"))
    order = m["dependency"]["order"]
    assert order, "의존 순서가 비어 있음"
    deps = m["dependency"]["deps"]
    # every module comes after the modules it references (measured case: a view that calls a function)
    pos = {n: i for i, n in enumerate(order)}
    for n, ds in deps.items():
        for d in ds:
            if n in pos and d in pos:
                assert pos[d] < pos[n], f"{d} 가 {n} 뒤에 있음"
    viewers = [n for n in order if m["modules"][n]["kind"] == "view" and any(
        m["modules"].get(d, {}).get("kind") == "function" for d in deps.get(n, []))]
    assert viewers, "함수를 부르는 뷰가 없음"


def _split_values(s):
    """Top-level comma split of an INSERT VALUES list (quotes and parentheses aware)."""
    out, cur, depth, q, i = [], [], 0, False, 0
    while i < len(s):
        ch = s[i]
        if q:
            cur.append(ch)
            if ch == "'":
                if i + 1 < len(s) and s[i + 1] == "'":
                    cur.append("'")
                    i += 1
                else:
                    q = False
        elif ch == "'":
            q = True
            cur.append(ch)
        elif ch in "()":
            depth += 1 if ch == "(" else -1
            cur.append(ch)
        elif ch == "," and depth == 0:
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    out.append("".join(cur).strip())
    return out


def _candidates(s):
    """A literal and, when it is JSON, every string inside it (omit values copied into JSON columns)."""
    out = {s}
    if s[:1] in "[{":
        try:
            stack = [json.loads(s)]
        except ValueError:
            return out
        while stack:
            x = stack.pop()
            if isinstance(x, str):
                out.add(x)
            elif isinstance(x, dict):
                stack.extend(x.values())
            elif isinstance(x, list):
                stack.extend(x)
    return out


def test_t7_omit_columns_and_values():
    """T7 (column level, 2026-12-10): (1) omit columns are in no INSERT; (2) omit values found in other
    columns are reported by table.column and count (values never shown) and must be in the allowed list
    of the test settings (tests/conf/t7_allowed.json). Personal data columns are exported and marked."""
    cfg = load("export_src.json", "export")
    m = read_json(os.path.join(SRC_EXPORT, "manifest.json"))
    allowed = set(json.load(open(conf("t7_allowed.json"), encoding="utf-8"))["allowed"])
    # (1)
    lines = with_omit = 0
    for n, t in m["tables"].items():
        if t["action"] != "data":
            continue
        hidden = set(t.get("omit", []) + t.get("auto_omit", []))
        for rel in t.get("files", []):
            with open(os.path.join(SRC_EXPORT, rel.replace("/", os.sep)), encoding="utf-8-sig") as f:
                for line in f:
                    if line.startswith("INSERT INTO "):
                        lines += 1
                        head = line.split(") VALUES (", 1)[0]
                        if any(qn(c) in head for c in hidden):
                            with_omit += 1
    assert lines and with_omit == 0, (lines, with_omit)
    # (2)
    c = Conn(cfg, secrets.get_password(cfg), readonly=True)
    origin = {}
    try:
        for n, t in sorted(m["tables"].items()):
            if t["action"] not in ("data", "structure_only"):  # structure_only secrets must not leak through other tables either
                continue
            for col in t.get("omit", []) + t.get("auto_omit", []):
                typ = c.scalar("SELECT TYPE_NAME(system_type_id) FROM sys.columns WHERE object_id = OBJECT_ID(%s)"
                               " AND name = %s", (qn(cfg.schema) + "." + qn(n), col))
                if typ not in ("nvarchar", "varchar", "nchar", "char"):
                    continue
                for (v,) in c.query(f"SELECT DISTINCT TOP 5000 {qn(col)} FROM {qn(cfg.schema)}.{qn(n)}"
                                    f" WHERE {qn(col)} IS NOT NULL AND LEN({qn(col)}) >= 8"):
                    origin.setdefault(v, set()).add(f"{n}.{col}")
    finally:
        c.close()
    lit = re.compile(r"N?'((?:[^']|'')*)'")
    ins = re.compile(r"INSERT INTO \S+\.\[([^\]]+)\] \((.*?)\) VALUES \((.*)\);$")
    hits = {}
    for root, _, fns in os.walk(SRC_EXPORT):
        for fn in fns:
            if not fn.endswith(".sql"):
                continue
            rel = os.path.relpath(os.path.join(root, fn), SRC_EXPORT).replace(os.sep, "/")
            with open(os.path.join(root, fn), encoding="utf-8-sig") as f:
                for line in f:
                    line = line.rstrip("\r\n")
                    mm = ins.match(line)
                    pairs = []
                    if mm:
                        cols = [x.strip().strip("[]") for x in mm.group(2).split(",")]
                        vals = _split_values(mm.group(3))
                        assert len(cols) == len(vals), rel
                        pairs = [(f"{mm.group(1)}.{col}", v) for col, v in zip(cols, vals)]
                    else:
                        pairs = [(rel, line)]
                    for where, v in pairs:
                        for x in lit.finditer(v):
                            for s in _candidates(x.group(1).replace("''", "'")):
                                for o in origin.get(s, ()):
                                    hits[(o, where)] = hits.get((o, where), 0) + 1
    print("omit 값이 다른 칸에 있음(값은 표시 안 함):")
    for (o, where), k in sorted(hits.items()):
        print(f"  {o} -> {where}: {k}")
    bad = sorted({where for (_, where) in hits} - allowed)
    assert not bad, f"허용 목록에 없는 칸에 omit 값: {bad}"
    personal = m["v1"]["personal"]
    assert personal and all(x["column"] in m["tables"][x["table"]]["columns"] for x in personal)


def test_t17_export_permission_error():
    cfg = load("export_src.json", "export")
    cfg.path = os.path.join(RUN, "t17_export")
    shutil.rmtree(cfg.path, ignore_errors=True)
    r = exporter.run(cfg, hooks=Hooks(export_query=lambda st: "SELECT * FROM sys.dm_os_volume_stats(DB_ID(), 1)"))
    assert r["code"] == 2
    md = open(r["report"], encoding="utf-8-sig").read()
    assert "권한 부족" in md and re.search(r"오류 (297|300)", md), md[-1500:]
    assert read_json(os.path.join(cfg.path, "manifest.json"))["status"] == "failed"
    with pytest.raises(Stop):
        verify.load_folder(cfg.path)
    for s in r["sent"]:
        check_select_only(s)  # T6: only SELECT went to the source
