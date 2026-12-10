"""V2: compare the target with the manifest (plan 6-3). Used inside the import transaction and by
the `verify` command. Rule differences (what the rules actually kept in the target) are counted apart."""
import os
import re

from . import catalog as catalog_mod
from . import ddl, secrets
from .conn import Conn, check_identity, schema_exists
from .exporter import COUNT_KEYS, MODULE_COUNT_KEY, build_files
from .report import EXIT_FAIL, Report
from .sqltext import normalize_module, rename_schema
from .util import SqlError, Stop, iso, now, qn, read_json, read_sql, sha256_bytes, sha256_text, sql_bytes, ts


class _ManifestRules:
    """Rules view that reproduces the manifest handling for regenerating target files."""

    def __init__(self, manifest):
        self.m = manifest
        self.personal_re = [re.compile(x) for x in (manifest.get("columns_rules") or {}).get("personal_patterns", [])]

    def table(self, name, rows):
        t = self.m["tables"].get(name)
        return (t["action"], "manifest") if t else ("structure_only", "target_only")

    def column(self, table, col):
        t = self.m["tables"].get(table)
        if not t or t["action"] == "exclude":
            return "keep"
        if col in t.get("omit", []):
            return "omit"
        if col in t.get("auto_omit", []):
            return "auto"
        return "keep"

    def personal(self, col):
        return any(r.search(col) for r in self.personal_re)


def renamed_catalog(tcat, tgt, src):
    """Module definitions renamed tgt -> src so files/hashes compare with the manifest."""
    if tgt == src:
        return tcat
    for m in tcat["modules"].values():
        m["definition"] = rename_schema(m["definition"], tgt, src, dq_is_string=not m["quoted_identifier"])
    return tcat


def v2(conn, manifest, tgt, folder, keep_rows=None, held_keep=None, out=print):
    """-> dict(mismatch=[...], rule=[...{kind,...}], target_only=[...], counts={src,tgt})."""
    src = manifest["source"]["schema"]
    tcat = catalog_mod.load(conn, tgt)
    tcat = renamed_catalog(tcat, tgt, src)
    tcat["schema"] = tgt
    files, meta = build_files(tcat, _ManifestRules(manifest), src)
    mism, rule, target_only = [], [], []
    mfiles = manifest["files"]
    keep_by_table = {}
    for k in keep_rows or []:
        keep_by_table.setdefault(k["table"], []).append(k["where"])

    def fhash(rel):
        return sha256_bytes(sql_bytes(files[rel])) if rel in files else None

    # objects present in manifest
    for name, info in sorted(manifest["tables"].items()):
        if info["action"] == "exclude":
            if name in tcat["tables"]:
                rule.append({"kind": "exclude 표", "object": name})
            continue
        if name not in tcat["tables"]:
            mism.append(f"표 없음: {name}")
            continue
        if fhash(info["file"]) != mfiles[info["file"]]:
            mism.append(f"표 객체 해시 다름: {name}")
        fk = info.get("fk_file")
        tfk = meta["tables"][name].get("fk_file")
        if fk != tfk or (fk and fhash(fk) != mfiles[fk]):
            mism.append(f"FK·CHECK(신뢰 안 함/꺼짐) 객체 해시 다름: {name}")
        tt = tcat["tables"][name]
        if info["action"] == "structure_only":
            if tt["rows"] > 0:
                rule.append({"kind": "structure_only 표(행 있음)", "object": name, "rows": tt["rows"]})
            continue
        # data table: count + checksum over the manifest column list
        cols = info["columns"]
        missing = [c for c in cols if c not in {x["name"] for x in tt["columns"]}]
        if missing:
            mism.append(f"칸 없음: {name}.{','.join(missing)}")
            continue
        if name in keep_by_table:
            _keep_compare(conn, tgt, folder, name, info, tt, keep_by_table[name], held_keep, mism, rule, src)
        else:
            r = conn.query(f"SELECT COUNT_BIG(*), CHECKSUM_AGG(BINARY_CHECKSUM({', '.join(qn(c) for c in cols)}))"
                           f" FROM {qn(tgt)}.{qn(name)}")[0]
            if int(r[0]) != info["count"] or r[1] != info["checksum"]:
                mism.append(f"표 건수·체크섬 다름: {name} (원본 {info['count']}/{info['checksum']} · 대상 {int(r[0])}/{r[1]})")
        for c in info.get("omit", []) + info.get("auto_omit", []):
            col = next((x for x in tt["columns"] if x["name"] == c), None)
            if col is None:
                continue
            cond = f"{qn(c)} IS NOT NULL"
            if col["default_def"]:
                cond += f" AND NOT ({qn(c)} = {col['default_def']})"
            n = int(conn.scalar(f"SELECT COUNT_BIG(*) FROM {qn(tgt)}.{qn(name)} WHERE {cond}"))
            if n:
                rule.append({"kind": "omit 칸 값", "object": f"{name}.{c}", "rows": n})
    for name in sorted(tcat["tables"]):
        if name not in manifest["tables"]:
            target_only.append({"type": "표", "name": name})
    # modules
    for name, mm in sorted(manifest["modules"].items()):
        tm = tcat["modules"].get(name)
        if tm is None:
            mism.append(f"모듈 없음: {name}")
            continue
        norm = normalize_module(tm["definition"])
        if sha256_text(norm) != mm["hash"]:
            mism.append(f"모듈 정의 해시 다름: {name} (줄 수 원본 {mm['lines']} · 대상 {norm.count(chr(10)) + 1})")
        if (tm["ansi_nulls"], tm["quoted_identifier"]) != (mm["ansi_nulls"], mm["quoted_identifier"]):
            mism.append(f"모듈 SET 옵션 다름: {name} (원본 ANSI_NULLS {mm['ansi_nulls']}·QUOTED_IDENTIFIER "
                        f"{mm['quoted_identifier']} · 대상 {tm['ansi_nulls']}·{tm['quoted_identifier']})")
        if tm["type"] != mm["type"]:
            mism.append(f"모듈 형식 다름: {name}")
    for name in sorted(tcat["modules"]):
        if name not in manifest["modules"]:
            m = tcat["modules"][name]
            if m["kind"] == "trigger" and manifest["tables"].get(m["parent"], {}).get("action") == "exclude":
                continue
            target_only.append({"type": m["kind"], "name": name})
    # sequences
    for name, ms in sorted(manifest["sequences"].items()):
        ts_ = tcat["sequences"].get(name)
        if ts_ is None:
            mism.append(f"시퀀스 없음: {name}")
            continue
        if ddl.sequence_def(ts_) != ms["def"]:
            mism.append(f"시퀀스 정의 다름: {name}")
        if ts_["next"] < ms["next"]:
            mism.append(f"시퀀스 다음 값 < 원본: {name} ({ts_['next']} < {ms['next']})")
        elif ts_["next"] > ms["next"]:
            rule.append({"kind": "시퀀스 다음 값", "object": name, "source": ms["next"], "target": ts_["next"]})
    for name in sorted(tcat["sequences"]):
        if name not in manifest["sequences"]:
            target_only.append({"type": "시퀀스", "name": name})
    for name, mt in sorted(manifest["types"].items()):
        tt = tcat["types"].get(name)
        if tt is None or ddl.type_def(tt) != mt["def"]:
            mism.append(f"사용자 형식 없음·다름: {name}")
    for name in sorted(tcat["types"]):
        if name not in manifest["types"]:
            target_only.append({"type": "사용자 형식", "name": name})
    # IDENTITY next values of data tables
    for name, mi in sorted(manifest["identity"].items()):
        if manifest["tables"].get(name, {}).get("action") != "data":
            continue
        ti = tcat["tables"].get(name, {}).get("identity")
        if ti is None:
            mism.append(f"IDENTITY 없음: {name}")
        elif ti["next"] < mi["next"]:
            mism.append(f"IDENTITY 다음 값 < 원본: {name} ({ti['next']} < {mi['next']})")
        elif ti["next"] > mi["next"]:
            rule.append({"kind": "IDENTITY 다음 값", "object": name, "source": mi["next"], "target": ti["next"]})
    # extended properties (table/column level of manifest tables)
    rel = "schema/extended_properties.sql"
    in_scope = [x for x in meta["xprops"] if x["table"] in manifest["tables"]]
    if sha256_bytes(sql_bytes(ddl.xprops_file(in_scope, src))) != mfiles[rel]:
        src_x = {(x["table"], x["column"], x["name"]): x["value"] for x in ddl.parse_xprops(read_sql(
            os.path.join(folder, rel.replace("/", os.sep))))}
        tgt_x = {(x["table"], x["column"], x["name"]): x["value"] for x in in_scope}
        diff = sorted(set(src_x.items()) ^ set(tgt_x.items()), key=str)
        mism.append(f"확장 속성 다름: {len(diff)}건 — " + "; ".join(f"{k[0]}.{k[1] or ''} {k[2]}" for k, _ in diff[:10]))
    # counts over manifest objects
    tcounts = {k: 0 for k in COUNT_KEYS}
    for k in COUNT_KEYS:
        tcounts[k] = meta["counts"][k]
    for name in tcat["tables"]:
        if name not in manifest["tables"]:
            t = tcat["tables"][name]
            _, c = ddl.table_file(t, tgt, src)
            for k, v in c.items():
                tcounts[k] -= v
            _, c2 = ddl.fk_file(t, tgt, src)
            tcounts["fk"] -= c2["fk"]
            tcounts["check"] -= c2["check"]
    for name, m in tcat["modules"].items():
        if name not in manifest["modules"] and name in meta["modules"]:
            tcounts[MODULE_COUNT_KEY[m["type"]]] -= 1
    tcounts["sequence"] -= sum(1 for n in tcat["sequences"] if n not in manifest["sequences"])
    tcounts["type"] -= sum(1 for n in tcat["types"] if n not in manifest["types"])
    tcounts["xprop"] = sum(1 for x in meta["xprops"] if x["table"] in manifest["tables"])
    for k in COUNT_KEYS:
        if tcounts[k] != manifest["counts"][k]:
            mism.append(f"객체 수 다름: {k} (원본 {manifest['counts'][k]} · 대상 {tcounts[k]})")
    for x in target_only:
        rule.append({"kind": "대상 고유 객체", "object": f"{x['type']} {x['name']}"})
    return {"mismatch": mism, "rule": rule, "target_only": target_only,
            "counts": {"source": manifest["counts"], "target": tcounts}}


def _keep_compare(conn, tgt, folder, name, info, tt, wheres, held_keep, mism, rule, src):
    """keepRows table: load the export data file into #src and compare rows by PK, leaving out
    the keepRows rows (plan 6-3)."""
    cols = info["columns"]
    pk = [p for p, _ in info["pk"]]
    full = f"{qn(tgt)}.{qn(name)}"
    clist = ", ".join(qn(c) for c in cols)
    tmp = "#src_v2"
    conn.execute(f"IF OBJECT_ID('tempdb..{tmp}') IS NOT NULL DROP TABLE {tmp}; "
                 f"IF OBJECT_ID('tempdb..#x_v2') IS NOT NULL DROP TABLE #x_v2;")
    conn.execute(f"SELECT TOP 0 {clist} INTO {tmp} FROM {full};")
    ident = any(c["identity"] and c["name"] in cols for c in tt["columns"])
    prefix_src = f"INSERT INTO {qn(src)}.{qn(name)} ("
    for rel in info.get("files", []):
        lines = [ln for ln in read_sql(os.path.join(folder, rel.replace("/", os.sep))).split("\r\n")
                 if ln.startswith("INSERT INTO")]
        for i in range(0, len(lines), 1000):
            batch = "\r\n".join(f"INSERT INTO {tmp} (" + ln[len(prefix_src):] for ln in lines[i:i + 1000])
            if ident:
                batch = f"SET IDENTITY_INSERT {tmp} ON;\r\n" + batch + f"\r\nSET IDENTITY_INSERT {tmp} OFF;"
            conn.execute(batch)
    pkl = ", ".join(qn(p) for p in pk)
    conn.execute(f"SELECT {pkl} INTO #x_v2 FROM {full} WHERE " + " OR ".join(f"({w})" for w in wheres) + ";")
    if held_keep and name in held_keep:
        conn.execute(f"INSERT INTO #x_v2 ({pkl}) SELECT {pkl} FROM {held_keep[name]};")
    on_x = " AND ".join(f"x.{qn(p)} = a.{qn(p)}" for p in pk)
    agg = f"COUNT_BIG(*), CHECKSUM_AGG(BINARY_CHECKSUM({', '.join('a.' + qn(c) for c in cols)}))"
    a = conn.query(f"SELECT {agg} FROM {full} a WHERE NOT EXISTS (SELECT 1 FROM #x_v2 x WHERE {on_x})")[0]
    b = conn.query(f"SELECT {agg} FROM {tmp} a WHERE NOT EXISTS (SELECT 1 FROM #x_v2 x WHERE {on_x})")[0]
    if tuple(a) != tuple(b):
        on_s = " AND ".join(f"s.{qn(p)} = a.{qn(p)}" for p in pk)
        diff = conn.query(
            f"SELECT TOP 20 {', '.join('a.' + qn(p) for p in pk)} FROM {full} a WHERE NOT EXISTS (SELECT 1 FROM #x_v2 x"
            f" WHERE {on_x}) AND NOT EXISTS (SELECT 1 FROM {tmp} s WHERE {on_s} AND BINARY_CHECKSUM("
            f"{', '.join('s.' + qn(c) for c in cols)}) = BINARY_CHECKSUM({', '.join('a.' + qn(c) for c in cols)}))")
        mism.append(f"표 건수·체크섬 다름(keepRows 제외): {name} (원본 {b[0]} · 대상 {a[0]}) 다른 행 PK: {diff}")
    on_s = " AND ".join(f"s.{qn(p)} = a.{qn(p)}" for p in pk)
    n = conn.scalar(
        f"SELECT COUNT_BIG(*) FROM {full} a WHERE (" + " OR ".join(f"({w})" for w in wheres) + ") AND NOT EXISTS ("
        f"SELECT 1 FROM {tmp} s WHERE {on_s} AND BINARY_CHECKSUM({', '.join('s.' + qn(c) for c in cols)})"
        f" = BINARY_CHECKSUM({', '.join('a.' + qn(c) for c in cols)}))")
    if n:
        rule.append({"kind": "keepRows 행", "object": name, "rows": int(n)})
    conn.execute(f"DROP TABLE {tmp}; DROP TABLE #x_v2;")


def report_v2(rep, res):
    rep.section("V2 — 결과 확인")
    rep.table(["유형", "원본", "대상", "결과"],
              [[k, res["counts"]["source"][k], res["counts"]["target"][k],
                "같음" if res["counts"]["source"][k] == res["counts"]["target"][k] else "다름"] for k in COUNT_KEYS],
              key="v2_counts")
    rep.section("불일치")
    rep.table(["불일치"], [[m] for m in res["mismatch"]], key="mismatch", limit=200)
    rep.section("규칙상 차이(대상에 실제로 남긴 것)")
    kinds = {}
    for r in res["rule"]:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    rep.table(["종류", "건수"], sorted(kinds.items()), key="rule_kinds")
    rep.table(["종류", "객체", "값"], [[r["kind"], r["object"], {k: v for k, v in r.items() if k not in ("kind", "object")}]
                                   for r in res["rule"]], key="rule", limit=300)
    rep.out(f"V2: 불일치 {len(res['mismatch'])}건 · 규칙상 차이 {len(res['rule'])}건 ("
            + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) + ")")
    for m in res["mismatch"][:20]:
        rep.out("  불일치: " + m)


def load_folder(path, check_hashes=True):
    """Read manifest and check status / file hashes (import 2 and verify)."""
    mp = os.path.join(path, "manifest.json")
    if not os.path.isfile(mp):
        raise Stop(f"import 폴더 아님(manifest.json 없음): {path}")
    m = read_json(mp)
    if m.get("status") != "ok" or m.get("v1", {}).get("result") not in ("통과", "변동"):
        raise Stop(f"실패한 export 는 import 하지 않음 (상태 {m.get('status')} · V1 {m.get('v1', {}).get('result')}"
                   f"{' · ' + str(m.get('failure', {}).get('reason')) if m.get('failure') else ''})")
    if check_hashes:
        from .util import sha256_file
        bad = []
        present = set()
        for top in ("schema", "data", "state"):
            for root, _, fns in os.walk(os.path.join(path, top)):
                for fn in fns:
                    present.add(os.path.relpath(os.path.join(root, fn), path).replace(os.sep, "/"))
        for rel, h in sorted(m["files"].items()):
            p = os.path.join(path, rel.replace("/", os.sep))
            if not os.path.isfile(p):
                bad.append(f"없음: {rel}")
            elif sha256_file(p) != h:
                bad.append(f"바뀜: {rel}")
        bad += [f"manifest 에 없음: {r}" for r in sorted(present - set(m["files"]))]
        if bad:
            raise Stop(f"파일 해시가 manifest 와 다름({len(bad)}건) — 손상되었거나 손으로 고친 파일",
                       detail={"files": "; ".join(bad[:30])})
    return m


def run_command(cfg, out=print):
    """`hmpdb verify` — V2 only, no writes to the target schema."""
    started = now()
    rep = Report("verify", out)
    conn = None
    res = None
    try:
        conn = Conn(cfg, secrets.get_password(cfg), readonly=False, label="verify")
        ident = check_identity(conn, cfg)
        if not schema_exists(conn, cfg.schema):
            raise Stop(f"대상 스키마 없음: {cfg.schema}")
        rep.say(f"import 폴더: {cfg.path}")
        m = load_folder(cfg.path)
        rep.kv("import 폴더", cfg.path, show=False)
        rep.kv("target dbms", f"{cfg.host}:{cfg.port} · {ident['server']} · DB {ident['database']} · 스키마 {cfg.schema}")
        rep.kv("source dbms", f"{m['source']['server']} · DB {m['source']['database']} · 스키마 {m['source']['schema']}"
                              f" · export 시각 {m['exported_at']}")
        res = v2(conn, m, cfg.schema, cfg.path, keep_rows=cfg.keep_rows, out=out)
        report_v2(rep, res)
        if res["mismatch"]:
            rep.fail()
        elif res["rule"] or m["v1"]["result"] == "변동" or ident["compat"] < m["source"]["compat"]:
            rep.warn()
    except (Stop, SqlError, Exception) as e:
        rep.error(e, "verify")
    finally:
        if conn:
            conn.close()
    folder = cfg.report_path or os.path.join(os.getcwd(), "report")
    md, _ = rep.write(folder, f"verify_{cfg.database}_{ts(started)}")
    rep.out(f"보고서: {md}")
    rep.out(f"종료 코드: {rep.code}")
    return {"code": rep.code, "report": md, "result": res}
