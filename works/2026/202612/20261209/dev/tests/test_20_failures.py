"""Failure paths against the target (plan 9-1): every import here ends in ROLLBACK or stops before writing.
Imports given hooks never COMMIT. 「대상 그대로」 = fingerprint before/after each test, and at the end a
re-export of the target compared byte for byte with the baseline export (_run/tgt_before)."""
import filecmp
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

from conftest import DEV, RUN, WRITTEN, cli, conf, copy_export, fingerprint, fp_diff, load, need_secret, rules_text, write_conf, answers
from hmpdb import importer, verify
from hmpdb.hooks import Hooks
from hmpdb.util import Stop, qn, read_json, read_sql, sha256_file, write_json, write_sql

SRC_EXPORT = os.path.join(RUN, "src_export")
TGT_BEFORE = os.path.join(RUN, "tgt_before")
SCRATCH = ("t4", "t18", "t20_export", "tgt_after_fail")  # copies with data (personal columns): removed at the end


@pytest.fixture(scope="module", autouse=True)
def _cleanup_run():
    yield
    for d in SCRATCH:
        shutil.rmtree(os.path.join(RUN, d), ignore_errors=True)


@pytest.fixture(scope="module")
def tgt():
    need_secret()
    assert os.path.isfile(os.path.join(SRC_EXPORT, "manifest.json"))
    assert os.path.isfile(os.path.join(TGT_BEFORE, "manifest.json"))
    cfg = load("import_tgt.json", "import")
    mk = importer.marker_path(cfg)
    assert not os.path.exists(mk), f"진행 중 표지 파일이 있음({mk}) — 다른 import 가 돌고 있지 않은지 확인하고 지운 뒤 실행"
    fp = fingerprint(cfg)
    return {"cfg": cfg, "fp": fp}


def _cfg(path=None, pre=False):
    cfg = load("import_tgt.json", "import")
    if path:
        cfg.path = path
    if not pre:
        cfg.pre_export = None
    return cfg


def _yes(cfg):
    return answers(cfg.database, "y")


def _same(tgt):
    d = fp_diff(tgt["fp"], fingerprint(tgt["cfg"]))
    assert not d, f"대상이 바뀜: {d}"


def _md(r):
    return open(r["report"], encoding="utf-8-sig").read()


def _js(r):
    return read_json(r["report"][:-3] + ".json")


def _rolled_back(r):
    md = _md(r)
    assert r["code"] == 2 and not r["committed"], md[-2000:]
    assert "ROLLBACK" in md, md[-2000:]
    return md


def _data_tables(m):
    return [n for n, t in sorted(m["tables"].items()) if t["action"] == "data" and t.get("files") and t["rows"] > 0]


# ---- T4: error in the middle of (4) -------------------------------------------------
def test_t4_bad_data_line(tgt):
    p = copy_export(SRC_EXPORT, os.path.join(RUN, "t4"))
    m = read_json(os.path.join(p, "manifest.json"))
    names = _data_tables(m)
    victim = names[len(names) // 2]
    rel = m["tables"][victim]["files"][0]
    fp = os.path.join(p, rel.replace("/", os.sep))
    lines = read_sql(fp).split("\r\n")
    k = next(i for i, ln in enumerate(lines) if ln.startswith("INSERT INTO "))
    lines[k] = f"INSERT INTO {qn(m['source']['schema'])}.{qn('t4_no_such_table')} VALUES (1);"
    write_sql(fp, "\r\n".join(lines))
    r = importer.run(_cfg(p), hooks=Hooks(skip_file_hash=True), ask=_yes(tgt["cfg"]))
    md = _rolled_back(r)
    e = _js(r)["errors"][0]
    assert e["number"] == 208 and e["where"] == "④ data" and victim in e.get("객체", ""), e
    assert "시도" not in e  # (4) is not retried
    _same(tgt)


# ---- T5 (1): V2 mismatch made inside the transaction ---------------------------------
def test_t5_v2_mismatch(tgt):
    m = read_json(os.path.join(SRC_EXPORT, "manifest.json"))
    s = tgt["cfg"].schema
    n = next(x for x in _data_tables(m) if m["tables"][x].get("pk") and not m["tables"][x].get("identity"))
    pk = m["tables"][n]["pk"][0][0]

    def touch(conn):
        conn.execute(f"DELETE TOP (1) FROM {qn(s)}.{qn(n)};")

    r = importer.run(_cfg(), hooks=Hooks(before_v2=touch), ask=_yes(tgt["cfg"]))
    md = _rolled_back(r)
    mm = [x["불일치"] for x in _js(r)["mismatch"]]
    assert "V2 불일치" in md and any(x.startswith(f"표 건수·체크섬 다름: {n} (") for x in mm), mm
    _same(tgt)


# ---- T5 (2): process killed in (4) -------------------------------------------------
KILL_CHILD = r"""
import sys
sys.path.insert(0, sys.argv[1])
from hmpdb import config, importer
from hmpdb.hooks import Hooks
cfg = config.load(sys.argv[2], 'import')
cfg.pre_export = None
it = iter([cfg.database, 'y'])
importer.run(cfg, hooks=Hooks(kill_at=lambda st, b: st == '④ data' and b >= 3), ask=lambda p: next(it, ''))
print('NOT KILLED')
"""


def test_t5_killed(tgt):
    cfg = tgt["cfg"]
    marker = importer.marker_path(cfg)
    assert not os.path.exists(marker)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        p = subprocess.run([sys.executable, "-c", KILL_CHILD, DEV, conf("import_tgt.json")], env=env, cwd=RUN,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=3600)
        out = p.stdout.decode("utf-8", "replace")
        assert p.returncode == 9 and "NOT KILLED" not in out, out[-2000:]
        assert os.path.exists(marker), "진행 중 표지 파일이 남아야 함"
        info = json.load(open(marker, encoding="utf-8"))
        assert info["path"] == cfg.path and cfg.database in info["target"] and info["started"]
        _same(tgt)  # the server rolled the transaction back when the connection dropped
        # next run tells about it (and stops at the DB name question: no stdin)
        code, out = cli(["import", "--config", conf("import_tgt.json")])
        assert ("끝나지 않은 import" in out and info["target"] in out and cfg.path in out
                and info["started"] in out), out
        assert code == 2 and not os.path.exists(marker)
    finally:
        if os.path.exists(marker):
            os.remove(marker)


# ---- T16 (1): confirmation answered n / empty / no stdin ---------------------------
@pytest.mark.parametrize("stdin,expect", [("{db}\nn\n", "y 가 아님"), ("{db}\n\n", "y 가 아님"),
                                          (None, "대상 DB 이름이 다르거나 입력 없음")])
def test_t16_no_confirm(tgt, stdin, expect):
    cfg = tgt["cfg"]
    marker = importer.marker_path(cfg)
    code, out = cli(["import", "--config", conf("import_tgt.json")],
                    stdin=None if stdin is None else stdin.format(db=cfg.database))
    assert code == 2 and expect in out, out
    if stdin is not None:  # the confirmation message was shown before BEGIN
        man = read_json(os.path.join(cfg.path, "manifest.json"))
        src = man["source"]
        for s in (src["server"], src["database"], src["schema"], man["exported_at"], man["tool"]["pc"], cfg.path,
                  f"{cfg.host}:{cfg.port}", cfg.expect_server, cfg.database, f"스키마 {cfg.schema}(",
                  "import 전체용량", "  데이터 파일: 빈 공간", "  로그 파일:   빈 공간", "최대 크기까지 늘 수 있는 양",
                  "늘어나야 할 양", "(import 파일 크기 × ", "  디스크 빈 공간: ", "진행하시겠습니까"):
            assert str(s) in out, (s, out)
            assert out.index(str(s)) <= out.index("진행하시겠습니까"), s  # shown before the question
    assert "BEGIN" not in out and not os.path.exists(marker)
    _same(tgt)


# ---- T16 (2) / T17 (1): space / permission errors are not retried --------------------
@pytest.mark.parametrize("num,label", [(1105, "공간 부족"), (229, "권한 부족"), (2760, "권한 부족")])
def test_t16_t17_error_in_schema_stage(tgt, num, label):
    hit = []

    def err(stage, key):
        if stage == "③ schema" and not hit:
            hit.append(key)
            return num
        return None

    screen = []
    r = importer.run(_cfg(), hooks=Hooks(error_after=err), ask=_yes(tgt["cfg"]), out=screen.append)
    md = _rolled_back(r)
    scr = "\n".join(screen)
    e = _js(r)["errors"][0]
    assert e["kind"] == label and e["number"] == num and e["파일"] == hit[0] and e["시도"] == 1, e
    assert e["message"] and e["객체"] and e["statement"].strip() and e["statement"] != hit[0], e
    for s in (f"[{label}] 오류 {num}: {e['message']}", f"  파일: {hit[0]}", f"  객체: {e['객체']}", "  시도: 1",
              "  문장: ", "  위치: ③ schema"):
        assert s in scr and s in md, (s, scr[-2000:])
    _same(tgt)


# ---- T18: an invalid view is retried 1 + 5 times, then the import fails ---------------
def test_t18_invalid_view(tgt):
    p = copy_export(SRC_EXPORT, os.path.join(RUN, "t18"))
    m = read_json(os.path.join(p, "manifest.json"))
    s = m["source"]["schema"]
    name = "zz_t18_invalid_view"
    rel = f"schema/views/{name}.sql"
    text = ("SET ANSI_NULLS ON;\r\nSET QUOTED_IDENTIFIER ON;\r\nGO\r\n"
            f"CREATE OR ALTER VIEW {qn(s)}.{qn(name)} AS SELECT x FROM {qn(s)}.{qn('t18_no_such_table')}\r\nGO\r\n")
    write_sql(os.path.join(p, rel.replace("/", os.sep)), text)
    m["modules"][name] = {"ansi_nulls": True, "file": rel, "hash": "", "kind": "view", "lines": 1, "parent": None,
                          "quoted_identifier": True, "type": "V"}
    m["dependency"]["order"].append(name)
    write_json(os.path.join(p, "manifest.json"), m)
    r = importer.run(_cfg(p), hooks=Hooks(skip_file_hash=True), ask=_yes(tgt["cfg"]))
    md = _rolled_back(r)
    bad = _js(r)["invalid_failed"]
    assert len(bad) == 1, bad
    assert (bad[0]["객체"] == f"view {name}" and bad[0]["파일"] == rel and bad[0]["시도 횟수"] == 6
            and bad[0]["오류 번호"] == 208 and bad[0]["메시지"]), bad
    assert f"view {name}" in md
    _same(tgt)


# ---- T20 / T21 (2): NOT NULL sensitive columns -------------------------------------
def _t20_rules():
    src = rules_text()
    # back to data: drop the table_action block (the three tables then follow types_file)
    src, k = re.subn(r"(?m)^  table_action:\n(?:    \S.*\n)+", "", src)
    assert k == 1, "table_action 블록을 찾지 못함"
    # the PK column external_api_key.api_key_id matches the api_key pattern: allow it (api_key stays auto omit)
    src, k = re.subn(r'(?m)^(  allow: \[)', r'\1"external_api_key.api_key_id", ', src)
    assert k == 1, "columns.allow 를 찾지 못함"
    path = conf("t20.rules.yml")
    with open(path, "w", encoding="utf-8") as f:
        f.write(src)
    WRITTEN.append(path)
    return path


@pytest.fixture(scope="module")
def t20_export(tgt):
    _t20_rules()
    out = os.path.join(RUN, "t20_export")
    shutil.rmtree(out, ignore_errors=True)
    write_conf("t20_export.json", "export_src.json", path="../../_run/t20_export", rules="t20.rules.yml")
    code, text = cli(["export", "--config", conf("t20_export.json")])
    return code, text, out


def test_t20_export_warns(t20_export):
    code, text, out = t20_export
    assert code == 1, text[-3000:]
    m = read_json(os.path.join(out, "manifest.json"))
    nn = {(w["table"], w["column"]): w["rows"] for w in m["v1"]["warnings"]["not_null_sensitive"]}
    for (t, c) in (("datasource", "db_password"), ("password_history", "password_hash"), ("external_api_key", "api_key")):
        assert m["tables"][t]["action"] == "data"
        assert nn.get((t, c), 0) > 0, (t, c, nn)
        assert f"경고: {t}.{c} ({nn[(t, c)]}행) — 이대로 import 하면 ④ 가 오류 515 로 실패" in text, (t, c, text[-3000:])


def test_t20_import_fails_515(tgt, t20_export):
    _, _, out = t20_export
    r = importer.run(_cfg(out), hooks=Hooks(), ask=_yes(tgt["cfg"]))
    md = _rolled_back(r)
    e = _js(r)["errors"][0]
    assert e["number"] == 515 and e["where"] == "④ data", e
    _same(tgt)


def test_t21_preexport_fails(tgt, t20_export):
    _, _, out = t20_export
    cfg = _cfg(out, pre=True)
    before = set(os.listdir(cfg.pre_export)) if os.path.isdir(cfg.pre_export) else set()
    old_hash = {d: sha256_file(os.path.join(cfg.pre_export, d, "manifest.json")) for d in before}
    r = importer.run(cfg, hooks=Hooks(), ask=_yes(tgt["cfg"]))
    new = sorted(set(os.listdir(cfg.pre_export)) - before)
    try:
        md = _md(r)
        assert r["code"] == 2 and "preExport 실패" in md, md[-3000:]
        assert "④ data" not in md and "BEGIN" not in md
        assert not os.path.exists(importer.marker_path(cfg))
        assert len(new) == 1 and new[0].startswith(f"{cfg.database}_{cfg.schema}_"), new
        folder = os.path.join(cfg.pre_export, new[0])
        assert folder in md
        pm = read_json(os.path.join(folder, "manifest.json"))
        assert pm["status"] == "failed" and pm["v1"]["result"] != "실패", (pm["status"], pm["v1"]["result"])
        assert pm["failure"]["reason"] == "preExport 실패(NOT NULL 민감 칸)", pm.get("failure")
        got = {(x["table"], x["column"]): x["rows"] for x in pm["failure"]["items"]}
        assert {("datasource", "db_password"), ("external_api_key", "api_key")} <= set(got), got
        assert all(v > 0 for v in got.values()) and "password_history" not in {t for t, _ in got}, got
        with pytest.raises(Stop):  # a failed P is refused
            verify.load_folder(folder)
        for d, h in old_hash.items():  # earlier pre folders are untouched
            assert sha256_file(os.path.join(cfg.pre_export, d, "manifest.json")) == h, d
        _same(tgt)
    finally:
        for d in new:
            shutil.rmtree(os.path.join(cfg.pre_export, d), ignore_errors=True)


# ---- last: the target is byte-for-byte as before ------------------------------------
def test_zz_target_unchanged(tgt):
    out = os.path.join(RUN, "tgt_after_fail")
    shutil.rmtree(out, ignore_errors=True)
    write_conf("tgt_after_fail.json", "export_tgt.json", path="../../_run/tgt_after_fail")
    code, text = cli(["export", "--config", conf("tgt_after_fail.json")])
    assert code in (0, 1), text[-2000:]
    diffs = []
    for top in ("schema", "data", "state"):
        a, b = os.path.join(TGT_BEFORE, top), os.path.join(out, top)
        fa = {os.path.relpath(os.path.join(r, f), a) for r, _, fs in os.walk(a) for f in fs}
        fb = {os.path.relpath(os.path.join(r, f), b) for r, _, fs in os.walk(b) for f in fs}
        diffs += [f"{top}/{x} (한쪽만)" for x in sorted(fa ^ fb)]
        diffs += [f"{top}/{x}" for x in sorted(fa & fb) if not filecmp.cmp(os.path.join(a, x), os.path.join(b, x), False)]
    assert not diffs, diffs[:30]
