"""Export flow 1-4: connection, path, full export, V1 (plan 4-1, 2, 6-3). Also the preExport mode (6-2)."""
import os

from . import __version__
from . import catalog as catalog_mod
from . import data as data_mod
from . import ddl, rules as rules_mod, secrets
from .conn import Conn, check_identity, has_perm, schema_exists
from .report import EXIT_FAIL, Report
from .sqltext import normalize_module, split_go
from .util import SqlError, Stop, iso, now, pc_name, qn, read_json, read_sql, safe_name, sha256_bytes, \
    sha256_text, sql_bytes, ts, write_json, write_sql

COUNT_KEYS = ("table", "column", "default", "pk", "uq", "check", "index", "fk", "xprop", "trigger",
              "view", "function_scalar", "function_inline", "function_table", "procedure", "sequence", "type")
MODULE_COUNT_KEY = {"V": "view", "FN": "function_scalar", "IF": "function_inline", "TF": "function_table",
                    "P": "procedure", "TR": "trigger"}


def module_rel(m):
    return f"schema/{catalog_mod.MODULE_DIR[m['kind']]}/{safe_name(m['name'])}.sql"


def build_files(cat, rules, label):
    """Generate every schema/state file text from a catalog. Shared by export and V2.
    Returns (files {rel: text}, meta) where meta holds per-table plan and counts."""
    src = cat["schema"]
    files = {"schema/00_schema.sql": ddl.schema_file(label)}
    tables, counts = {}, dict.fromkeys(COUNT_KEYS, 0)
    for name in sorted(cat["tables"]):
        t = cat["tables"][name]
        t["safe"] = safe_name(name)
        action, how = rules.table(name, t["rows"])
        info = {"action": action, "how": how}
        tables[name] = info
        if action == "exclude":
            continue
        text, c = ddl.table_file(t, src, label)
        rel = f"schema/tables/{t['safe']}.sql"
        files[rel] = text
        info["file"] = rel
        for k, v in c.items():
            counts[k] += v
        fk_text, c2 = ddl.fk_file(t, src, label)
        if fk_text:
            files[f"schema/foreign_keys/{t['safe']}.sql"] = fk_text
            info["fk_file"] = f"schema/foreign_keys/{t['safe']}.sql"
        counts["fk"] += c2["fk"]
        counts["check"] += c2["check"]
        omit, auto = [], []
        for col in t["columns"]:
            if col["computed"]:
                continue
            h = rules.column(name, col["name"])
            if h == "omit":
                omit.append(col["name"])
            elif h == "auto":
                auto.append(col["name"])
        info["omit"] = omit
        info["auto_omit"] = auto
        info["columns"] = [c["name"] for c in t["columns"] if not c["computed"] and c["name"] not in omit
                           and c["name"] not in auto]
        info["personal"] = [c for c in info["columns"] if rules.personal(c)]
        pk = data_mod.pk_columns(t)
        info["pk"] = [[n, d] for n, d in pk] if pk else None
        info["identity"] = any(c["identity"] for c in t["columns"])
        info["rows"] = t["rows"]
    for name in sorted(cat["types"]):
        files[f"schema/types/{safe_name(name)}.sql"] = ddl.type_file(cat["types"][name], label)
        counts["type"] += 1
    for name in sorted(cat["sequences"]):
        files[f"schema/sequences/{safe_name(name)}.sql"] = ddl.sequence_file(cat["sequences"][name], label)
        counts["sequence"] += 1
    modules = {}
    for name in sorted(cat["modules"]):
        m = cat["modules"][name]
        if m["kind"] == "trigger" and tables.get(m["parent"], {}).get("action") == "exclude":
            continue
        rel = module_rel(m)
        files[rel] = ddl.module_file(m, label)
        counts[MODULE_COUNT_KEY[m["type"]]] += 1
        norm = normalize_module(m["definition"])
        modules[name] = {"kind": m["kind"], "type": m["type"], "file": rel, "hash": sha256_text(norm),
                         "lines": norm.count("\n") + 1, "ansi_nulls": m["ansi_nulls"],
                         "quoted_identifier": m["quoted_identifier"], "parent": m["parent"]}
    xp = [x for x in cat["xprops"] if tables.get(x["table"], {}).get("action") != "exclude"]
    files["schema/extended_properties.sql"] = ddl.xprops_file(xp, label)
    counts["xprop"] = len(xp)
    seq_lines = "".join(f"ALTER SEQUENCE {qn(label)}.{qn(n)} RESTART WITH {cat['sequences'][n]['next']};\r\n"
                        for n in sorted(cat["sequences"]))
    files["state/sequences_current.sql"] = seq_lines + "GO\r\n"
    id_lines = ""
    identity = {}
    for n in sorted(cat["tables"]):
        t = cat["tables"][n]
        if t["identity"] is None or tables[n]["action"] == "exclude":
            continue
        idn = t["identity"]
        identity[n] = idn
        reseed = idn["next"] - idn["increment"] if idn["used"] else idn["next"]
        id_lines += f"DBCC CHECKIDENT (N'{qn(label)}.{qn(n)}', RESEED, {reseed});\r\n"
    files["state/identity_current.sql"] = id_lines + "GO\r\n"
    return files, {"tables": tables, "counts": counts, "modules": modules, "identity": identity, "xprops": xp}


def catalog_counts(conn, schema, tables_meta, cat):
    """Independent counts (V1): catalog per-table counts minus excluded tables."""
    per, other = catalog_mod.object_counts(conn, schema)
    total = dict.fromkeys(COUNT_KEYS, 0)
    for t, c in per.items():
        if tables_meta.get(t, {}).get("action") == "exclude":
            continue
        for k, v in c.items():
            total[k] += v
    for k, v in other.items():
        total[k] += v
    return total


def run(cfg, hooks=None, out=print, pre=None):
    """Export. pre = {'manifest', 'drop_target_only', 'folder'} for the preExport mode.
    Returns dict(code, report, manifest_path, warnings, failed_reason)."""
    started = now()
    rep = Report("export" if not pre else "preExport", out)
    result = {"code": EXIT_FAIL, "report": None, "path": None, "manifest": None}
    path = pre["folder"] if pre else cfg.path
    conn = None
    manifest = None
    try:
        # (1) connection
        pw = secrets.get_password(cfg)
        conn = Conn(cfg, pw, readonly=True, label="export")
        if hooks is not None:
            conn.hooks = hooks
        ident = check_identity(conn, cfg)
        schema = cfg.schema
        if not schema_exists(conn, schema):
            raise Stop(f"스키마 없음: {schema}")
        missing = [p for p in ("SELECT", "VIEW DEFINITION") if not has_perm(conn, schema, "SCHEMA", p)]
        if missing:
            raise Stop(f"권한 없음: 스키마 {schema} 의 " + " · ".join(missing))
        # (2) path
        rep.say(f"export 폴더: {path}")
        result["path"] = path
        try:
            os.makedirs(path, exist_ok=True)
            probe = os.path.join(path, ".hmpdb_write_test")
            with open(probe, "wb") as f:
                f.write(b"x")
            os.remove(probe)
        except OSError as e:
            raise Stop(f"export 폴더에 쓸 수 없음: {path} ({e})")
        mpath = os.path.join(path, "manifest.json")
        if os.path.exists(mpath):
            old = read_json(mpath)
            s = old.get("source", {})
            if (s.get("server"), (s.get("database") or "").lower(), s.get("schema")) != \
                    (ident["server"], ident["database"].lower(), schema):
                raise Stop(f"이 폴더에는 다른 DB·스키마의 export 가 있음({s.get('server')} / {s.get('database')} / "
                           f"{s.get('schema')}) — 덮지 않음")
        rep.section("source")
        rep.kv("export 폴더", path, show=False)
        rep.kv("source dbms", f"{cfg.host}:{cfg.port} · {ident['server']} · SQL Server {ident['version']} · "
                              f"DB {ident['database']} · 스키마 {schema} · 정렬 {ident['db_collation']} · "
                              f"호환성 수준 {ident['compat']}")
        # (3) export
        rules = rules_mod.from_manifest(pre["manifest"], pre["drop_target_only"]) if pre else rules_mod.load(cfg.rules)
        source = {"host": cfg.host, "port": cfg.port, "server": ident["server"], "version": ident["version"],
                  "major": ident["major"], "database": ident["database"], "schema": schema,
                  "server_collation": ident["server_collation"], "db_collation": ident["db_collation"],
                  "tempdb_collation": ident["tempdb_collation"], "compat": ident["compat"]}
        manifest = {"format": 1, "tool": {"version": __version__, "pc": pc_name()}, "status": "running",
                    "source": source, "exported_at": iso(started),
                    "rules": {"mode": "preExport" if pre else "rules", "sha": rules.sha},
                    "columns_rules": rules.columns_rules(), "bucket_over_rows": rules.bucket_over_rows}
        write_json(mpath, manifest)
        if hooks is not None and getattr(hooks, "export_query", None):
            q = hooks.export_query("③")
            if q:
                rep.say("시험 hook 사용: ③ 조회 끼워 넣기")
                conn.query(q)
        rep.say("카탈로그 읽는 중…")
        cat = catalog_mod.load(conn, schema)
        deps = catalog_mod.dependencies(conn, schema, cat)
        order, table_funcs = catalog_mod.dependency_order(cat, deps)
        files, meta = build_files(cat, rules, schema)
        tables = meta["tables"]
        for n, info in tables.items():
            if info["action"] == "data" and info["pk"]:
                pkn = {p for p, _ in info["pk"]}
                bad = pkn & set(info["omit"] + info["auto_omit"])
                if bad:
                    raise Stop(f"PK 칸은 omit 할 수 없음: {n}.{', '.join(sorted(bad))} — 규칙 파일의 allow 에 넣거나 "
                               f"표를 structure_only 로 정하세요")
        hashes = {}
        rep.say(f"schema/state 파일 쓰는 중… ({len(files)}개)")
        for rel, text in files.items():
            hashes[rel] = write_sql(os.path.join(path, rel.replace("/", os.sep)), text)
        # data
        warnings = {"unclassified": [], "auto_omit": [], "not_null_sensitive": [], "variation": [],
                    "list_only": []}
        data_tables = [n for n in sorted(tables) if tables[n]["action"] == "data"]
        rep.say(f"데이터 쓰는 중… (표 {len(data_tables)}개)")
        for i, n in enumerate(data_tables, 1):
            t = cat["tables"][n]
            info = tables[n]
            data_mod.check_supported(t)
            cols = [c for c in t["columns"] if c["name"] in set(info["columns"])]
            bucket = t["rows"] > rules.bucket_over_rows and info["pk"] is not None
            written, fh = None, {}
            for attempt in range(3):
                before = data_mod.count_rows(conn, schema, n)
                written, fh = data_mod.export_table(conn, schema, t, cols, path, bucket, hooks)
                after = data_mod.count_rows(conn, schema, n)
                if before == written == after:
                    break
            else:
                warnings["variation"].append({"table": n, "before": before, "written": written, "after": after})
            info["written"] = written
            info["files"] = sorted(fh)
            info["bucket"] = bucket
            hashes.update(fh)
            cs = data_mod.checksum(conn, schema, n, info["columns"])
            info["count"] = cs["rows"] if cs else written
            info["checksum"] = cs["checksum"] if cs else None
            if i % 100 == 0:
                rep.out(f"  … {i}/{len(data_tables)}")
        # remove files this export did not write (schema/ data/ state/ only)
        removed = 0
        for top in ("schema", "data", "state"):
            base = os.path.join(path, top)
            for root, dirs, fns in os.walk(base, topdown=False):
                for fn in fns:
                    rel = os.path.relpath(os.path.join(root, fn), path).replace(os.sep, "/")
                    if rel not in hashes:
                        os.remove(os.path.join(root, fn))
                        removed += 1
                if root != base and not os.listdir(root):
                    os.rmdir(root)
        # (4) V1
        rep.section("V1 — export 결과 확인")
        v1_fail = []
        cat_counts = catalog_counts(conn, schema, tables, cat)
        for k in COUNT_KEYS:
            if cat_counts.get(k, 0) != meta["counts"].get(k, 0):
                v1_fail.append(f"객체 수 {k}: 카탈로그 {cat_counts.get(k, 0)} ≠ 파일 {meta['counts'].get(k, 0)}")
        for name, mm in meta["modules"].items():
            text = read_sql(os.path.join(path, mm["file"].replace("/", os.sep)))
            batches = split_go(text)
            if len(batches) < 2 or sha256_text(normalize_module(batches[1])) != mm["hash"]:
                v1_fail.append(f"모듈 정의 해시 다름: {name}")
        for n in data_tables:
            info = tables[n]
            hidden = set(info["omit"] + info["auto_omit"])
            for rel in info["files"]:
                with open(os.path.join(path, rel.replace("/", os.sep)), "r", encoding="utf-8-sig") as f:
                    for line in f:
                        if line.startswith("INSERT INTO"):
                            head = line.split(") VALUES (", 1)[0]
                            found = [c for c in hidden if qn(c) in head]
                            if found:
                                v1_fail.append(f"민감 칸이 데이터 파일에 있음: {n}.{','.join(found)} ({rel})")
                            break
        # warnings
        for n in sorted(tables):
            info = tables[n]
            if info["action"] == "exclude":
                continue
            t = cat["tables"][n]
            if info.get("how") == "unclassified":
                mb = conn.scalar(
                    "SELECT CAST(SUM(au.used_pages) * 8 / 1024.0 AS decimal(18,2)) FROM sys.partitions pa"
                    " JOIN sys.allocation_units au ON au.container_id = pa.partition_id"
                    " WHERE pa.object_id = OBJECT_ID(%s)", (qn(schema) + "." + qn(n),))
                warnings["unclassified"].append({"table": n, "rows": t["rows"], "mb": float(mb or 0),
                                                 "action": info["action"], "columns": [c["name"] for c in t["columns"]],
                                                 "auto_omit": info["auto_omit"]})
            for c in info["auto_omit"]:
                warnings["auto_omit"].append({"table": n, "column": c})
            if info["action"] == "data":
                for cname in info["omit"] + info["auto_omit"]:
                    c = next(x for x in t["columns"] if x["name"] == cname)
                    if (not c["nullable"] and c["default_def"] is None and not c["computed"]) or c["identity"]:
                        warnings["not_null_sensitive"].append({
                            "table": n, "column": cname, "rows": info.get("count", t["rows"]),
                            "identity": c["identity"]})
        if not pre:
            listed = set(rules.types) | set(rules.table_action)
            warnings["list_only"] = sorted(x for x in listed if x not in cat["tables"])
        manifest.update({
            "tables": {n: (info if info["action"] != "exclude" else {"action": "exclude", "how": info["how"]})
                       for n, info in tables.items()},
            "modules": meta["modules"],
            "sequences": {n: {"next": s["next"], "def": ddl.sequence_def(s)} for n, s in cat["sequences"].items()},
            "types": {n: {"def": ddl.type_def(ty)} for n, ty in cat["types"].items()},
            "identity": meta["identity"],
            "counts": meta["counts"],
            "dependency": {"order": order, "table_functions": table_funcs, "deps": deps},
            "files": hashes,
        })
        v1_result = "실패" if v1_fail else ("변동" if warnings["variation"] else "통과")
        personal = [{"table": n, "column": c, "rows": tables[n].get("count", tables[n]["rows"])}
                    for n in data_tables for c in tables[n]["personal"]]
        manifest["v1"] = {"result": v1_result, "failures": v1_fail, "warnings": warnings, "personal": personal}
        rep.kv("V1 결과", v1_result)
        for f in v1_fail:
            rep.say(f"- 실패: {f}")
        _report_warnings(rep, warnings)
        rep.section("개인정보 칸(표시 · 일반 데이터와 같이 export)")
        rep.table(["표", "칸", "행 수"], [[x["table"], x["column"], x["rows"]] for x in personal], key="personal")
        rep.out(f"개인정보 칸(표시만 · export 함) {len(personal)}개 · 표 {len({x['table'] for x in personal})}개")
        pre_fail = []
        if pre:
            pre_fail = [w for w in warnings["not_null_sensitive"] if w["rows"] > 0]
            if pre_fail:
                rep.say("preExport 실패: data 로 담는 행 있는 표에 NOT NULL 민감 칸이 있음 — 이 P 로 되돌리면 ④ 가 오류 515 로 실패")
        if v1_fail or pre_fail:
            manifest["status"] = "failed"
            manifest["failure"] = {"reason": "V1 실패" if v1_fail else "preExport 실패(NOT NULL 민감 칸)",
                                   "items": v1_fail or pre_fail}
            rep.fail()
        else:
            manifest["status"] = "ok"
            if any(warnings[k] for k in warnings):
                rep.warn()
        write_json(mpath, manifest)
        rep.section("요약")
        rep.kv("표", f"data {sum(1 for x in tables.values() if x['action'] == 'data')} · structure_only "
                    f"{sum(1 for x in tables.values() if x['action'] == 'structure_only')} · exclude "
                    f"{sum(1 for x in tables.values() if x['action'] == 'exclude')}")
        rep.kv("객체 수", ", ".join(f"{k} {meta['counts'][k]}" for k in COUNT_KEYS))
        rep.kv("파일", f"{len(hashes)}개 · 지운 이전 파일 {removed}개")
        rep.kv("export 시간", f"{(now() - started).total_seconds():.0f}초")
        result["warnings"] = warnings
        result["manifest"] = manifest
    except KeyboardInterrupt as e:
        rep.error(Stop("중단(Ctrl+C)"), "export")
        _mark_failed(path, manifest, "중단")
    except (Stop, SqlError, Exception) as e:
        rep.error(e, "export")
        _mark_failed(path, manifest, getattr(e, "msg", None) or str(e))
    finally:
        if conn:
            result["sent"] = list(conn.sent)
            conn.close()
    result["code"] = rep.code
    if path and os.path.isdir(path):
        md, js = rep.write(os.path.join(path, "report"), f"export_{ts(started)}")
        rep.out(f"보고서: {md}")
        result["report"] = md
    rep.out(f"종료 코드: {rep.code}")
    return result


def _mark_failed(path, manifest, reason):
    if not path or manifest is None:
        return
    manifest["status"] = "failed"
    manifest["failure"] = {"reason": reason}
    write_json(os.path.join(path, "manifest.json"), manifest)


def _report_warnings(rep, w):
    if w["unclassified"]:
        rep.section("경고: 미분류 표")
        rep.table(["표", "행 수", "MB", "처리", "자동 omit 칸", "칸"],
                  [[x["table"], x["rows"], x["mb"], x["action"], ",".join(x["auto_omit"]), ",".join(x["columns"])]
                   for x in w["unclassified"]])
    if w["auto_omit"]:
        rep.section("경고: 자동 omit 칸")
        rep.table(["표", "칸"], [[x["table"], x["column"]] for x in w["auto_omit"]])
    if w["not_null_sensitive"]:
        rep.section("경고: NOT NULL 민감 칸(DEFAULT 없음)")
        rep.table(["표", "칸", "행 수", "안내"],
                  [[x["table"], x["column"], x["rows"],
                    (f"이대로 import 하면 ④ 가 오류 {'545' if x['identity'] else '515'} 로 실패 — " if x["rows"] else "")
                    + "structure_only 로 돌리거나 그 칸을 export(omit 에서 빼거나 allow)"]
                   for x in w["not_null_sensitive"]])
        for x in w["not_null_sensitive"]:
            if x["rows"]:
                rep.out(f"경고: {x['table']}.{x['column']} ({x['rows']}행) — 이대로 import 하면 ④ 가 오류 "
                        f"{'545' if x['identity'] else '515'} 로 실패")
    if w["variation"]:
        rep.section("경고: export 중 변동")
        rep.table(["표", "읽기 전", "쓴 행", "읽은 뒤"], [[x["table"], x["before"], x["written"], x["after"]]
                                                   for x in w["variation"]])
    if w["list_only"]:
        rep.section("경고: 목록에만 있음")
        rep.say(", ".join(w["list_only"]))
    n = sum(len(v) for v in w.values())
    rep.out(f"경고 {n}건 (미분류 {len(w['unclassified'])} · 자동 omit {len(w['auto_omit'])} · NOT NULL 민감 칸 "
            f"{len(w['not_null_sensitive'])} · 변동 {len(w['variation'])} · 목록에만 {len(w['list_only'])})")
