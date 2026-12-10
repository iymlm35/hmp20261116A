"""Import flow 1-4 (plan 4-2, 6-1, 6-2): full rebuild of the target schema in ONE transaction;
any error, V2 mismatch, exception, disconnect or Ctrl+C leaves the target as it was (ROLLBACK)."""
import json
import os
import shutil

from . import catalog as catalog_mod
from . import ddl, exporter, secrets, verify
from .conn import Conn, check_identity, has_perm, schema_exists
from .report import EXIT_FAIL, Report
from .sqltext import rename_schema, split_go
from .util import SqlError, Stop, fmt_mb, iso, now, qn, read_sql, ts

SP = "hmpdb_sp"
RETRIES = 5
DATA_BATCH = 1000
# Space one import transaction needs, as multiples of the import file size (T9 2026-12-10: data 5.4x, log 9.3x, rounded up)
DATA_FACTOR = 6
LOG_FACTOR = 10


class InvalidLeft(Exception):
    def __init__(self, stage, items):
        super().__init__(f"{stage}: invalid 항목 {len(items)}개가 다시 시도 {RETRIES}회 뒤에도 남음")
        self.stage = stage
        self.items = items


def _ask_stdin(prompt):
    try:
        return input(prompt)
    except (EOFError, OSError):
        return ""


def marker_path(cfg):
    return os.path.join(cfg.config_dir, f"import_{cfg.database}_{cfg.schema}.running")


def run(cfg, hooks=None, out=print, ask=None):
    ask = ask or _ask_stdin
    started = now()
    rep = Report("import", out)
    res = {"code": EXIT_FAIL, "report": None, "committed": False}
    conn, marker, imp = None, None, None
    stage = ["①"]
    try:
        mp = marker_path(cfg)
        if os.path.exists(mp):
            try:
                info = json.load(open(mp, encoding="utf-8"))
            except Exception:
                info = {}
            rep.say(f"끝나지 않은 import 가 있었음: 대상 {info.get('target')} · import 폴더 {info.get('path')} · "
                    f"시작 {info.get('started')} — 표지 파일을 지우고 계속")
            os.remove(mp)
        if hooks is not None:
            rep.say("시험 hook 사용: " + hooks.describe() + " — 이 import 는 COMMIT 하지 않음")
        # (1) connection, write target, permissions
        conn = Conn(cfg, secrets.get_password(cfg), readonly=False, label="import")
        ident = check_identity(conn, cfg)
        if not cfg.allow_write:
            raise Stop("쓰기 대상 아님: 설정에 import.allowWrite: true 가 없음 — 쓰지 않음")
        tgt = cfg.schema
        exists = schema_exists(conn, tgt)
        _check_perms(conn, cfg, tgt, exists)
        # (2) path
        stage[0] = "②"
        rep.say(f"import 폴더: {cfg.path}")
        rep.kv("import 폴더", cfg.path, show=False)
        m = verify.load_folder(cfg.path, check_hashes=not (hooks is not None and hooks.skip_file_hash))
        src = m["source"]["schema"]
        compat_warn = _check_target(ident, m, rep)
        for k in cfg.keep_rows:
            t = m["tables"].get(k["table"])
            if not t or t["action"] != "data" or not t.get("pk"):
                raise Stop(f"keepRows 는 PK 있는 data 표만: {k['table']}")
        tcat = catalog_mod.load(conn, tgt) if exists else {"schema": tgt, "tables": {}, "sequences": {},
                                                             "types": {}, "modules": {}, "xprops": []}
        for n, mt in m["types"].items():
            if n in tcat["types"] and ddl.type_def(tcat["types"][n]) != mt["def"]:
                raise Stop(f"대상 사용자 형식이 원본과 다름: {n}")
        other = conn.query(
            "SELECT OBJECT_SCHEMA_NAME(fk.parent_object_id) + '.' + OBJECT_NAME(fk.parent_object_id) + ' ' + fk.name"
            " FROM sys.foreign_keys fk WHERE OBJECT_SCHEMA_NAME(fk.referenced_object_id) = %s"
            " AND OBJECT_SCHEMA_NAME(fk.parent_object_id) <> %s", (tgt, tgt))
        if other:
            raise Stop("다른 스키마의 FK 가 대상 스키마의 표를 가리킴 — 그 FK 를 먼저 떼어 주세요: "
                       + ", ".join(r[0] for r in other))
        ft = conn.query("SELECT OBJECT_NAME(object_id) FROM sys.fulltext_indexes WHERE OBJECT_SCHEMA_NAME(object_id) = %s",
                        (tgt,))
        if ft:
            raise Stop("트랜잭션 안에서 다룰 수 없는 객체(전체 텍스트 인덱스): " + ", ".join(r[0] for r in ft))
        if src != tgt:
            rep.say(f"대상 스키마 이름 {tgt} ≠ 원본 {src}: 정의 안의 스키마 이름을 바꿈")
        # (3) confirm
        stage[0] = "③ 확인"
        typed = (ask(f"대상 DB 이름을 직접 입력하세요 ({cfg.host}:{cfg.port}): ") or "").strip()
        rep.kv("대상 DB 이름 입력", typed or "(입력 없음)", show=False)
        if typed.lower() != ident["database"].lower():
            raise Stop("확인 안 됨: 대상 DB 이름이 다르거나 입력 없음 — 쓰지 않음")
        cap = _capacity(conn, cfg, m)
        rep.section("확인 메시지")
        for line in _confirm_lines(cfg, ident, m, tgt, exists, cap):
            rep.say(line)
        rep.table(["큰 표", "크기"], [[n, fmt_mb(s)] for n, s in cap["largest"]], key="largest")
        ans = (ask("진행하시겠습니까? (y/N) ") or "").strip()
        rep.kv("답", ans or "(입력 없음)", show=False)
        if ans.lower() != "y":
            raise Stop("진행하지 않음(y 가 아님) — 쓰지 않음")
        # preExport
        stage[0] = "③ preExport"
        _pre_export(cfg, m, exists, rep, out)
        # marker, transaction
        marker = mp
        with open(marker, "w", encoding="utf-8") as f:
            json.dump({"target": f"{cfg.host}:{cfg.port}/{cfg.database}/{tgt}", "path": cfg.path,
                       "started": iso(started)}, f, ensure_ascii=False)
        imp = _Import(conn, rep, hooks, m, cfg, tgt, src, tcat, stage)
        imp.execute()
        stage[0] = "⑨ V2"
        if hooks is not None and hooks.before_v2:
            rep.say("시험 hook: ④ V2 직전 문장 실행")
            hooks.before_v2(conn)
        r = verify.v2(conn, m, tgt, cfg.path, keep_rows=cfg.keep_rows, held_keep=imp.keep_tmp, out=out)
        verify.report_v2(rep, r)
        if r["mismatch"]:
            raise Stop(f"V2 불일치 {len(r['mismatch'])}건 — COMMIT 하지 않음")
        imp.report()
        if hooks is not None:
            conn.execute("ROLLBACK TRANSACTION")
            rep.say("시험 hook: COMMIT 하지 않고 ROLLBACK 함(대상은 import 전 그대로)")
            imp.in_tran = False
        else:
            stage[0] = "COMMIT"
            conn.execute("COMMIT TRANSACTION")
            imp.in_tran = False
            if conn.scalar("SELECT @@TRANCOUNT") != 0:
                raise Stop("COMMIT 뒤 @@TRANCOUNT 가 0 이 아님")
            res["committed"] = True
            rep.say("COMMIT")
        if r["rule"] or compat_warn or m["v1"]["result"] == "변동":
            rep.warn()
    except KeyboardInterrupt:
        rep.error(Stop("중단(Ctrl+C)"), stage[0])
        _rollback(conn, rep)
    except InvalidLeft as e:
        rep.fail()
        rep.say(f"[실패] {e}")
        rep.section("invalid 항목(실패)")
        rep.table(["객체", "파일", "시도 횟수", "오류 번호", "메시지"],
                  [[x["label"], x["file"], x["attempts"], x["number"], x["message"]] for x in e.items], key="invalid_failed")
        if imp:
            imp.report()
        _rollback(conn, rep)
    except Exception as e:  # Stop, SqlError, other
        rep.error(e, stage[0])
        if imp:
            imp.report()
        _rollback(conn, rep)
    finally:
        folder = cfg.report_path or os.path.join(os.getcwd(), "report")
        rep.kv("import 시간", f"{(now() - started).total_seconds():.0f}초", show=False)
        md, _ = rep.write(folder, f"import_{cfg.database}_{ts(started)}")
        rep.out(f"보고서: {md}")
        res["report"] = md
        if marker and os.path.exists(marker):
            os.remove(marker)
        if conn:
            conn.close()
    res["code"] = rep.code
    rep.out(f"종료 코드: {rep.code}")
    return res


def _rollback(conn, rep):
    if conn is None:
        return
    try:
        if conn.scalar("SELECT @@TRANCOUNT"):
            conn.execute("ROLLBACK TRANSACTION")
            rep.say("ROLLBACK — 대상은 import 전 그대로")
        else:
            rep.say("ROLLBACK — 트랜잭션이 이미 되돌려짐(XACT_ABORT · 서버) 또는 시작 전 — 대상은 import 전 그대로")
    except Exception as e:  # connection lost: the server rolls back by itself
        rep.say(f"ROLLBACK 을 보내지 못함({e}) — 연결이 끊기면 SQL Server 가 트랜잭션을 되돌림")


def _check_perms(conn, cfg, tgt, exists):
    missing = []
    db = cfg.database
    for p in ("CREATE TABLE", "CREATE VIEW", "CREATE FUNCTION", "CREATE PROCEDURE", "CREATE TYPE"):
        if not has_perm(conn, db, "DATABASE", p):
            missing.append(f"DB 의 {p}")
    if exists:
        if not has_perm(conn, tgt, "SCHEMA", "ALTER"):
            missing.append(f"스키마 {tgt} 의 ALTER")
        if not has_perm(conn, tgt, "SCHEMA", "CREATE SEQUENCE"):
            missing.append(f"스키마 {tgt} 의 CREATE SEQUENCE")
        owner_ok = conn.scalar(
            "SELECT CASE WHEN (SELECT USER_NAME(principal_id) FROM sys.schemas WHERE name = %s) = USER_NAME()"
            " OR IS_ROLEMEMBER('db_owner') = 1 OR IS_ROLEMEMBER('db_ddladmin') = 1 OR IS_SRVROLEMEMBER('sysadmin') = 1"
            " THEN 1 ELSE 0 END", (tgt,))
        if owner_ok != 1:
            missing.append(f"DBCC CHECKIDENT(스키마 {tgt} 소유자 또는 sysadmin·db_owner·db_ddladmin)")
        if cfg.pre_export:
            for p in ("SELECT", "VIEW DEFINITION"):
                if not has_perm(conn, tgt, "SCHEMA", p):
                    missing.append(f"preExport: 스키마 {tgt} 의 {p}")
    else:
        if not has_perm(conn, db, "DATABASE", "CREATE SCHEMA"):
            missing.append("DB 의 CREATE SCHEMA")
    if missing:
        raise Stop("권한 없음(쓰기 전에 멈춤): " + " · ".join(missing))


def _check_target(ident, m, rep):
    s = m["source"]
    bad = []
    if ident["tempdb_collation"] != s["tempdb_collation"] or ident["server_collation"] != s["server_collation"]:
        bad.append(f"서버 정렬 {ident['server_collation']} ≠ 원본 {s['server_collation']}")
    if ident["db_collation"] != s["db_collation"]:
        bad.append(f"DB 정렬 {ident['db_collation']} ≠ 원본 {s['db_collation']}")
    if s.get("major") != 16:
        bad.append(f"원본 판 {s.get('version')} — 지원하지 않음")
    if bad:
        raise Stop("지원하지 않음: " + " · ".join(bad))
    if ident["compat"] < s["compat"]:
        rep.say(f"경고: 대상 호환성 수준 {ident['compat']} < 원본 {s['compat']}")
        return True
    return False


def _capacity(conn, cfg, m):
    size = 0
    per = {}
    for rel in m["files"]:
        p = os.path.join(cfg.path, rel.replace("/", os.sep))
        s = os.path.getsize(p)
        size += s
        if rel.startswith("data/"):
            tname = rel[5:].split("/")[0]
            tname = tname[:-4] if tname.endswith(".sql") else tname
            per[tname] = per.get(tname, 0) + s
    files = conn.query(
        "SELECT type, CAST(size AS bigint) * 8192, CAST(FILEPROPERTY(name, 'SpaceUsed') AS bigint) * 8192,"
        " max_size, growth, is_percent_growth FROM sys.database_files WHERE type IN (0, 1)")
    agg = {0: {"size": 0, "used": 0, "grow": 0, "unlimited": False}, 1: {"size": 0, "used": 0, "grow": 0, "unlimited": False}}
    for typ, sz, used, mx, growth, pct in files:
        a = agg[typ]
        a["size"] += sz
        a["used"] += used or 0
        if mx == -1:
            a["unlimited"] = True
        elif growth:
            a["grow"] += max(0, mx * 8192 - sz)
    tmp = conn.query("SELECT CAST(SUM(CAST(size AS bigint)) * 8192 AS bigint), MAX(max_size) FROM tempdb.sys.database_files")
    try:
        disk = conn.query(
            "SELECT DISTINCT vs.volume_mount_point, CAST(vs.available_bytes AS bigint) FROM sys.database_files f"
            " CROSS APPLY sys.dm_os_volume_stats(DB_ID(), f.file_id) vs")
        disk_txt = ", ".join(f"{d[0]} {fmt_mb(d[1])}" for d in disk)
    except SqlError as e:
        if e.number not in (297, 300):
            raise
        disk_txt = "확인하지 못함(권한 없음)"
    largest = sorted(per.items(), key=lambda x: -x[1])[:10]
    return {"size": size, "data_need": size * DATA_FACTOR, "log_need": size * LOG_FACTOR,
            "need": size * (DATA_FACTOR + LOG_FACTOR), "data": agg[0], "log": agg[1], "tempdb": tmp[0], "disk": disk_txt,
            "largest": largest}


def _free_txt(a, need):
    free = a["size"] - a["used"]
    room = "무제한" if a["unlimited"] else fmt_mb(a["grow"])
    grow = max(0, need - free)
    short = "" if a["unlimited"] or need <= free + a["grow"] else " · 모자람"
    return f"빈 공간 {fmt_mb(free)} · 최대 크기까지 늘 수 있는 양 {room} · 늘어나야 할 양 {fmt_mb(grow)}{short}"


def _pc_free(base):
    p = base
    while p and not os.path.exists(p):
        parent = os.path.dirname(p)
        if parent == p:
            break
        p = parent
    try:
        return fmt_mb(shutil.disk_usage(p).free)
    except OSError:
        return "확인하지 못함"


def _confirm_lines(cfg, ident, m, tgt, exists, cap):
    s = m["source"]
    pre = "없음"
    if cfg.pre_export:
        pre = (f"{cfg.pre_export} (그 아래 새 폴더에 씀) · 이 PC 디스크 빈 공간 {_pc_free(cfg.pre_export)}"
               if exists else "건너뜀(대상 스키마 없음)")
    tmp_max = "무제한" if cap["tempdb"][1] == -1 else fmt_mb((cap["tempdb"][1] or 0) * 8192)
    return [
        f"source dbms: {s['server']} · SQL Server {s['version']} · DB {s['database']} · 스키마 {s['schema']} · "
        f"정렬 {s['db_collation']} · 호환성 수준 {s['compat']}",
        f"             export 시각 {m['exported_at']} · export 한 PC {m['tool']['pc']} · V1 결과 {m['v1']['result']}",
        f"import 폴더: {cfg.path}",
        f"target dbms: {cfg.host}:{cfg.port} · {ident['server']} · SQL Server {ident['version']} · DB {ident['database']} · "
        f"스키마 {tgt}({'있음' if exists else '새로 만듦'}) · 정렬 {ident['db_collation']} · 호환성 수준 {ident['compat']} · "
        f"계정 {cfg.user}",
        f"preExport: {pre}",
        f"import 전체용량 {fmt_mb(cap['size'])}으로 target dbms 에 {fmt_mb(cap['need'])}의 용량을 필요로 합니다.",
        f"  데이터 파일: {_free_txt(cap['data'], cap['data_need'])} · 필요 {fmt_mb(cap['data_need'])}(import 파일 크기 × {DATA_FACTOR})",
        f"  로그 파일:   {_free_txt(cap['log'], cap['log_need'])} · 필요 {fmt_mb(cap['log_need'])}(import 파일 크기 × {LOG_FACTOR})",
        f"  tempdb:      파일 크기 {fmt_mb(cap['tempdb'][0])} · 최대 크기 {tmp_max} (사용량은 볼 수 없음)",
        f"  디스크 빈 공간: {cap['disk']}",
    ]


def _pre_export(cfg, m, exists, rep, out):
    rep.section("preExport")
    if not cfg.pre_export:
        rep.kv("preExport", "없음")
        return None
    if not exists:
        rep.kv("preExport", "건너뜀(대상 스키마 없음) — 잘못 만든 스키마는 실행 담당자가 DB 도구로 지움")
        return None
    folder = os.path.join(cfg.pre_export, f"{cfg.database}_{cfg.schema}_{ts()}")
    r = exporter.run(cfg, hooks=None, out=lambda s: out("  [preExport] " + s),
                     pre={"manifest": m, "drop_target_only": cfg.drop_target_only, "folder": folder})
    rep.kv("preExport 폴더", folder)
    w = r.get("warnings") or {}
    rep.kv("preExport V1", (r.get("manifest") or {}).get("v1", {}).get("result", "실패"), show=False)
    rep.kv("preExport 경고", f"자동 omit {len(w.get('auto_omit', []))} · NOT NULL 민감 칸 "
                           f"{len(w.get('not_null_sensitive', []))} · 변동 {len(w.get('variation', []))}", show=False)
    if r["code"] == EXIT_FAIL:
        raise Stop("preExport 실패 — 대상에 쓰지 않음", detail={"preExport 폴더": folder, "보고서": r.get("report")})
    rep.section("되돌려지지 않는 것(preExport 폴더로 되돌릴 때)")
    nopk = [n for n, t in m["tables"].items() if t["action"] == "data" and not t.get("pk")
            and (t.get("omit") or t.get("auto_omit"))]
    for line in [
        "이번 import 가 지운 행의 omit 칸 값 — P 에 없으므로 되돌림 import 는 NULL·DEFAULT 로 넣음",
        "이번 import 가 칸을 없앤 data 표의 omit 칸 값 · PK 없는 data 표의 omit 칸 값"
        + (f"(해당 표: {', '.join(sorted(nopk))})" if nopk else "(해당 표 없음)"),
        "구조가 달라 다시 만든 structure_only 표에서 대상에만 있던 칸의 값(NOT NULL·DEFAULT 없음이면 되돌림이 ⑤ 오류 515)",
        "이번 import 에서 형식이 바뀐 같은 이름 칸의 값(보고서의 「형식이 바뀐 칸」)",
        "시퀀스·IDENTITY 다음 값(내려가지 않음 — 되돌림 import 에서 규칙상 차이로 셈)",
        "다시 만든 객체의 권한(GRANT·DENY)",
        "P 를 만든 뒤 대상에 들어온 쓰기",
    ]:
        rep.say("- " + line)
    return folder


class _Import:
    """The transaction body: steps 1-8 (plan 6-1 순서)."""

    def __init__(self, conn, rep, hooks, m, cfg, tgt, src, tcat, stage):
        self.c, self.rep, self.hooks, self.m, self.cfg = conn, rep, hooks, m, cfg
        self.tgt, self.src, self.tcat, self.stage = tgt, src, tcat, stage
        self.path = cfg.path
        self.in_tran = False
        self.keep_tmp = {}
        self.omit_tmp = {}
        self.struct_tmp = {}
        self.pre_next = {"seq": {n: s["next"] for n, s in tcat["sequences"].items()},
                         "id": {n: t["identity"]["next"] for n, t in tcat["tables"].items() if t.get("identity")}}
        self.retried = []
        self.dropped_xprops = []
        self.type_changes = []
        self.notes = []
        self.batches = 0

    # ---- helpers -------------------------------------------------------
    def T(self, name):
        return f"{qn(self.tgt)}.{qn(name)}"

    def file_text(self, rel, dq_string=False):
        text = read_sql(os.path.join(self.path, rel.replace("/", os.sep)))
        if self.src != self.tgt and not rel.startswith("data/"):
            text = rename_schema(text, self.src, self.tgt, dq_is_string=dq_string)
        return text

    def run(self, sql, where=None):
        try:
            self.c.execute(sql)
        except SqlError as e:
            e.context = {"단계": self.stage[0], **({"객체": where} if where else {})}
            raise

    def _hook_error(self, key, sql=None):
        if self.hooks is not None and self.hooks.error_after:
            num = self.hooks.error_after(self.stage[0], key)
            if num:
                raise SqlError(num, f"시험 hook: 문장 결과를 오류 {num} 로 바꿔 돌려줌", sql or key)

    def _kill(self):
        if self.hooks is not None and self.hooks.kill_at and self.hooks.kill_at(self.stage[0], self.batches):
            os._exit(9)

    def run_items(self, stage, items):
        """invalid items: continue, then retry (first try + up to 5 retries) with a savepoint per file."""
        self.stage[0] = stage
        if not items:
            return
        self.run("SET XACT_ABORT OFF")
        pending = items
        attempts = {}
        last = {}
        for rnd in range(RETRIES + 1):
            invalid = []
            for key, label, batches in pending:
                attempts[key] = attempts.get(key, 0) + 1
                self.c.execute(f"SAVE TRANSACTION {SP}")
                try:
                    for b in batches:
                        self.c.execute(b)
                    self._hook_error(key, batches[-1] if batches else None)
                except SqlError as e:
                    e.context = {"단계": stage, "파일": key, "객체": label, "시도": attempts[key]}
                    if e.is_permission or e.is_space:
                        raise
                    tc, xs = self.c.trancount_state()
                    if xs != 1:
                        e.context["XACT_STATE"] = xs
                        raise
                    self.c.execute(f"ROLLBACK TRANSACTION {SP}")
                    invalid.append((key, label, batches))
                    last[key] = e
                    continue
                if attempts[key] > 1:
                    self.retried.append({"stage": stage, "file": key, "label": label, "success_try": attempts[key]})
            pending = invalid
            if not pending:
                break
        self.run("SET XACT_ABORT ON")
        if pending:
            raise InvalidLeft(stage, [{"label": l, "file": k, "attempts": attempts[k], "number": last[k].number,
                                       "message": last[k].message} for k, l, _ in pending])

    def item(self, rel, label, dq_string=False):
        return (rel, label, split_go(self.file_text(rel, dq_string)))

    # ---- body ----------------------------------------------------------
    def execute(self):
        c, m, tcat = self.c, self.m, self.tcat
        self.run("SET XACT_ABORT ON")
        self.run("BEGIN TRANSACTION")
        self.in_tran = True
        mt = {n: t for n, t in m["tables"].items()}
        # decide
        to_drop, recreate_struct, keep_struct = [], [], []
        for n, info in sorted(mt.items()):
            if info["action"] == "exclude" or n not in tcat["tables"]:
                continue
            if info["action"] == "data":
                to_drop.append(n)
            else:
                text, _ = ddl.table_file(tcat["tables"][n], self.tgt, self.src)
                from .util import sha256_bytes, sql_bytes
                if sha256_bytes(sql_bytes(text)) == m["files"][info["file"]]:
                    keep_struct.append(n)
                else:
                    recreate_struct.append(n)
                    to_drop.append(n)
        target_only_tables = sorted(n for n in tcat["tables"] if n not in mt)
        if self.cfg.drop_target_only:
            to_drop += target_only_tables
        drop_set = set(to_drop)
        kept_manifest = set(keep_struct)
        self.recreate_struct = recreate_struct
        self.notes.append(f"다시 만들 표 {len(to_drop)}개(구조가 다른 structure_only {len(recreate_struct)}개) · "
                          f"그대로 둘 structure_only {len(keep_struct)}개 · 대상 고유 표 {len(target_only_tables)}개"
                          f"({'지움' if self.cfg.drop_target_only else '남김'})")
        # (1) hold
        self.stage[0] = "① 보관"
        i = 0
        for n in sorted(mt):
            info = mt[n]
            if info["action"] != "data" or n not in tcat["tables"]:
                continue
            tcols = {x["name"] for x in tcat["tables"][n]["columns"]}
            hid = [x for x in info.get("omit", []) + info.get("auto_omit", []) if x in tcols]
            gone = [x for x in info.get("omit", []) + info.get("auto_omit", []) if x not in tcols]
            if gone:
                self.notes.append(f"지금 대상에 없는 omit 칸(보관 안 함 · NULL/DEFAULT): {n}.{','.join(gone)}")
            if not hid:
                continue
            pk = [p for p, _ in info["pk"]] if info.get("pk") else None
            if not pk or any(p not in tcols for p in pk):
                self.notes.append(f"PK 로 짝지을 수 없는 표의 omit 칸(NULL/DEFAULT 로 둠): {n}.{','.join(hid)}")
                continue
            i += 1
            tmp = f"#h{i}"
            self.run(f"SELECT {', '.join(qn(x) for x in pk + hid)} INTO {tmp} FROM {self.T(n)};", n)
            self.omit_tmp[n] = (tmp, pk, hid)
        for k in self.cfg.keep_rows:
            n = k["table"]
            if n not in tcat["tables"]:
                continue
            i += 1
            tmp = f"#k{i}"
            self.run(f"SELECT * INTO {tmp} FROM {self.T(n)} WHERE ({k['where']});", n)
            if n in self.keep_tmp:
                self.run(f"INSERT INTO {self.keep_tmp[n]} SELECT * FROM {tmp};", n)
            else:
                self.keep_tmp[n] = tmp
        for n in recreate_struct:
            i += 1
            tmp = f"#s{i}"
            self.run(f"SELECT * INTO {tmp} FROM {self.T(n)};", n)
            self.struct_tmp[n] = tmp
        # (2) detach and drop
        self.stage[0] = "② 떼기·DROP"
        detached = []
        for tn, t in sorted(tcat["tables"].items()):
            for fk in t["fks"]:
                ref = fk["ref_table"] if fk["ref_schema"] == self.tgt else None
                if tn in drop_set:
                    if ref in drop_set and ref != tn:  # other dropped table: drop first so DROP TABLE order is free
                        self.run(f"ALTER TABLE {self.T(tn)} DROP CONSTRAINT {qn(fk['name'])};", f"{tn}.{fk['name']}")
                    continue  # otherwise goes with the table
                kept_other = tn not in mt or mt[tn]["action"] == "exclude"
                if tn in kept_manifest or (ref in drop_set):
                    self.run(f"ALTER TABLE {self.T(tn)} DROP CONSTRAINT {qn(fk['name'])};", f"{tn}.{fk['name']}")
                    if kept_other:
                        fake = {"name": tn, "fks": [fk], "checks": []}
                        text, _ = ddl.fk_file(fake, self.tgt, self.tgt)
                        detached.append((f"(떼어 둔 FK) {tn}.{fk['name']}", f"{tn}.{fk['name']}", split_go(text)))
            if tn in kept_manifest:
                for ck in t["checks"]:
                    if ck["untrusted"] or ck["disabled"]:
                        self.run(f"ALTER TABLE {self.T(tn)} DROP CONSTRAINT {qn(ck['name'])};", f"{tn}.{ck['name']}")
        # type-changed sequences: detach DEFAULTs of kept tables that use them
        seq_drop, seq_alter, seq_create = [], [], []
        for n, ms in sorted(m["sequences"].items()):
            ts_ = tcat["sequences"].get(n)
            if ts_ is None:
                seq_create.append(n)
                continue
            tdef = ddl.sequence_def(ts_)
            if tdef == ms["def"]:
                continue
            if tdef.split(" INCREMENT BY ")[0] != ms["def"].split(" INCREMENT BY ")[0]:
                seq_drop.append(n)
                seq_create.append(n)
            else:
                seq_alter.append(n)
        if self.cfg.drop_target_only:
            seq_drop_only = sorted(n for n in tcat["sequences"] if n not in m["sequences"])
        else:
            seq_drop_only = []
        detached_defaults = []
        for sn in seq_drop + seq_drop_only:
            for tn, t in sorted(tcat["tables"].items()):
                if tn in drop_set:
                    continue
                for col in t["columns"]:
                    d = col["default_def"] or ""
                    if sn.lower() in d.lower() and "next value for" in d.lower():
                        self.run(f"ALTER TABLE {self.T(tn)} DROP CONSTRAINT {qn(col['default_name'])};", tn)
                        if sn in seq_drop:
                            con = "" if col["default_system_named"] else f"CONSTRAINT {qn(col['default_name'])} "
                            detached_defaults.append((f"(떼어 둔 DEFAULT) {tn}.{col['name']}", f"{tn}.{col['name']}",
                                                      [f"ALTER TABLE {self.T(tn)} ADD {con}DEFAULT {d} FOR {qn(col['name'])};"]))
        # schemabound modules on dropped tables
        detached_mods = []
        bound = [x for x in tcat["modules"].values() if x["schema_bound"]]
        if bound and drop_set:
            deps = catalog_mod.dependencies(c, self.tgt, {**tcat, "modules": {x["name"]: x for x in bound}})
            for x in bound:
                if set(deps.get(x["name"], [])) & drop_set:
                    self.run(f"DROP {_drop_kind(x)} {self.T(x['name'])};", x["name"])
                    if x["name"] not in m["modules"]:
                        detached_mods.append((f"(떼어 둔 SCHEMABINDING 모듈) {x['name']}", x["name"],
                                              [ddl.module_file(x, self.tgt)]))
                    self.notes.append(f"SCHEMABINDING 모듈을 지웠다가 다시 만듦(권한 없어짐): {x['name']}")
        for n in to_drop:
            self.run(f"DROP TABLE {self.T(n)};", n)
        for n, mm in sorted(m["modules"].items()):
            tm = tcat["modules"].get(n)
            if tm and tm["type"] != mm["type"] and not (tm["schema_bound"] and n in {d[1] for d in detached_mods}):
                self.run(f"DROP {_drop_kind(tm)} {self.T(n)};", n)
                self.notes.append(f"형식이 바뀐 모듈을 지웠다가 다시 만듦(권한 없어짐): {n}")
        if self.cfg.drop_target_only:
            for n, tm in sorted(tcat["modules"].items()):
                if n not in m["modules"] and not (tm["kind"] == "trigger" and tm["parent"] in drop_set):
                    self.run(f"DROP {_drop_kind(tm)} {self.T(n)};", n)
            for n in sorted(tcat["types"]):
                if n not in m["types"]:
                    self.run(f"DROP TYPE {self.T(n)};", n)
        for n in seq_drop + seq_drop_only:
            self.run(f"DROP SEQUENCE {self.T(n)};", n)
        # (3) schema
        items = []
        if not schema_exists_in(c, self.tgt):
            items.append(("schema/00_schema.sql", f"스키마 {self.tgt}", split_go(self.file_text("schema/00_schema.sql"))))
        for n in sorted(m["types"]):
            if n not in tcat["types"]:
                items.append(self.item(f"schema/types/{_safe(n)}.sql", f"형식 {n}"))
        for n in seq_create:
            items.append(self.item(f"schema/sequences/{_safe(n)}.sql", f"시퀀스 {n}"))
        for n in seq_alter:
            rest = m["sequences"][n]["def"].split(" ", 2)[2]  # drop "AS <type>"
            items.append((f"ALTER SEQUENCE {n}", f"시퀀스 {n}", [f"ALTER SEQUENCE {self.T(n)} {rest};"]))
        tf = m["dependency"]["table_functions"]
        for n in tf:
            mm = m["modules"][n]
            items.append(self.item(mm["file"], f"{mm['kind']} {n}", not mm["quoted_identifier"]))
        for n in sorted(mt):
            info = mt[n]
            if info["action"] == "exclude" or n in kept_manifest:
                continue
            items.append(self.item(info["file"], f"표 {n}"))
        self.run_items("③ schema", items)
        # (4) data
        self.stage[0] = "④ data"
        for n in sorted(mt):
            info = mt[n]
            if info["action"] != "data":
                continue
            for rel in info.get("files", []):
                lines = read_sql(os.path.join(self.path, rel.replace("/", os.sep))).split("\r\n")
                if lines and lines[-1] == "":
                    lines.pop()
                if self.src != self.tgt:
                    a, b = f"INSERT INTO {qn(self.src)}.", f"INSERT INTO {qn(self.tgt)}."
                    sa, sb = f"SET IDENTITY_INSERT {qn(self.src)}.", f"SET IDENTITY_INSERT {qn(self.tgt)}."
                    lines = [b + ln[len(a):] if ln.startswith(a) else (sb + ln[len(sa):] if ln.startswith(sa) else ln)
                             for ln in lines]
                batch = None
                for j in range(0, len(lines), DATA_BATCH):
                    self.batches += 1
                    self._kill()
                    batch = "\r\n".join(lines[j:j + DATA_BATCH])
                    self.run(batch, f"{n} ({rel})")
                self._hook_error(rel, batch)
        # (5) restore held values
        self.stage[0] = "⑤ 되돌림"
        for n, tmp in sorted(self.keep_tmp.items()):
            info = mt[n]
            pk = [p for p, _ in info["pk"]]
            cols = self._common_cols(n, tmp)
            on = " AND ".join(f"t.{qn(p)} = k.{qn(p)}" for p in pk)
            self.run(f"DELETE t FROM {self.T(n)} t WHERE EXISTS (SELECT 1 FROM {tmp} k WHERE {on});", n)
            self._insert_from(n, tmp, cols)
        for n, tmp in sorted(self.struct_tmp.items()):
            cols = self._common_cols(n, tmp)
            self._insert_from(n, tmp, cols)
        for n, (tmp, pk, hid) in sorted(self.omit_tmp.items()):
            on = " AND ".join(f"t.{qn(p)} = h.{qn(p)}" for p in pk)
            sets = ", ".join(f"t.{qn(x)} = h.{qn(x)}" for x in hid)
            self.run(f"UPDATE t SET {sets} FROM {self.T(n)} t JOIN {tmp} h ON {on};", n)
            self._type_changes(n, hid)
        # (6) foreign keys
        items = []
        for n in sorted(mt):
            info = mt[n]
            if info["action"] != "exclude" and info.get("fk_file"):
                items.append(self.item(info["fk_file"], f"FK {n}"))
        self.run_items("⑥ foreign_keys", items + detached + detached_defaults)
        # (7) modules
        items = []
        for n in m["dependency"]["order"]:
            if n in tf:
                continue
            mm = m["modules"][n]
            items.append(self.item(mm["file"], f"{mm['kind']} {n}", not mm["quoted_identifier"]))
        self.run_items("⑦ 모듈", items + detached_mods)
        self.run("SET ANSI_NULLS ON; SET QUOTED_IDENTIFIER ON;")
        self.stage[0] = "⑦ 확장 속성"
        self._xprops(mt)
        # (8) state
        self.stage[0] = "⑧ state"
        self._state(mt, to_drop)

    def _common_cols(self, n, tmp):
        new = self.c.query("SELECT name FROM sys.columns WHERE object_id = OBJECT_ID(%s) AND is_computed = 0",
                           (self.T(n),))
        old = self.c.query(f"SELECT name FROM tempdb.sys.columns WHERE object_id = OBJECT_ID('tempdb..{tmp}')")
        oldn = {r[0] for r in old}
        cols = [r[0] for r in new if r[0] in oldn]
        self._type_changes(n, cols)
        return cols

    def _type_changes(self, n, cols):
        old = {x["name"]: x for x in self.tcat["tables"].get(n, {}).get("columns", [])}
        for r in self.c.query(
                "SELECT c.name, TYPE_NAME(c.system_type_id), c.max_length, c.precision, c.scale FROM sys.columns c"
                " WHERE c.object_id = OBJECT_ID(%s)", (self.T(n),)):
            if r[0] in cols and r[0] in old:
                o = old[r[0]]
                before = ddl.base_type_sql(o["base_type"], o["max_length"], o["precision"], o["scale"])
                after = ddl.base_type_sql(r[1], r[2], r[3], r[4])
                if before != after:
                    self.type_changes.append({"table": n, "column": r[0], "before": before, "after": after})

    def _insert_from(self, n, tmp, cols):
        if not cols:
            return
        ident = self.c.scalar("SELECT COUNT(*) FROM sys.identity_columns WHERE object_id = OBJECT_ID(%s) AND name IN ("
                              + ",".join("%s" for _ in cols) + ")", tuple([self.T(n)] + cols))
        cl = ", ".join(qn(x) for x in cols)
        sql = f"INSERT INTO {self.T(n)} ({cl}) SELECT {cl} FROM {tmp};"
        if ident:
            sql = f"SET IDENTITY_INSERT {self.T(n)} ON;\r\n{sql}\r\nSET IDENTITY_INSERT {self.T(n)} OFF;"
        self.run(sql, n)

    def _xprops(self, mt):
        want = ddl.parse_xprops(self.file_text("schema/extended_properties.sql"))
        scope = {n for n, t in mt.items() if t["action"] != "exclude"}
        have = {}
        for t, minor, col, name in self.c.query(
                "SELECT o.name, ep.minor_id, c.name, ep.name FROM sys.extended_properties ep"
                " JOIN sys.tables o ON o.object_id = ep.major_id"
                " LEFT JOIN sys.columns c ON c.object_id = ep.major_id AND c.column_id = ep.minor_id"
                " WHERE ep.class = 1 AND o.schema_id = SCHEMA_ID(%s)", (self.tgt,)):
            if t in scope:
                have[(t, col if minor else None, name)] = True
        stmts = []
        keys = set()
        for x in want:
            k = (x["table"], x["column"], x["name"])
            keys.add(k)
            stmts.append(ddl.xprop_stmt(x, self.tgt, "sp_updateextendedproperty" if k in have else "sp_addextendedproperty"))
        for k in sorted(have, key=str):
            if k not in keys:
                t, col, name = k
                s = (f"EXEC sys.sp_dropextendedproperty @name = {ddl.nstr(name)}, @level0type = N'SCHEMA',"
                     f" @level0name = {ddl.nstr(self.tgt)}, @level1type = N'TABLE', @level1name = {ddl.nstr(t)}")
                if col:
                    s += f", @level2type = N'COLUMN', @level2name = {ddl.nstr(col)}"
                stmts.append(s + ";")
                self.dropped_xprops.append({"table": t, "column": col, "name": name})
        for j in range(0, len(stmts), 200):
            self.run("\r\n".join(stmts[j:j + 200]), "확장 속성")

    def _state(self, mt, recreated):
        m = self.m
        cur = _seq_next(self.c, self.tgt)
        for n, ms in sorted(m["sequences"].items()):
            # next = max(source next, target next before import); never lowered (plan 6-1 8)
            want = max(ms["next"], self.pre_next["seq"].get(n, ms["next"]))
            if cur.get(n) is None or cur[n] < want:
                self.run(f"ALTER SEQUENCE {self.T(n)} RESTART WITH {want};", n)
        ids = {}
        for name, last, inc, curv in self.c.query(
                "SELECT t.name, CAST(ic.last_value AS decimal(38,0)), CAST(ic.increment_value AS decimal(38,0)),"
                " CAST(IDENT_CURRENT(QUOTENAME(SCHEMA_NAME(t.schema_id)) + N'.' + QUOTENAME(t.name)) AS decimal(38,0))"
                " FROM sys.identity_columns ic JOIN sys.tables t ON t.object_id = ic.object_id"
                " WHERE t.schema_id = SCHEMA_ID(%s)", (self.tgt,)):
            ids[name] = (None if last is None else int(last), int(inc), int(curv))
        for n in sorted(set(recreated)):
            if n not in ids or n not in mt:
                continue
            last, inc, curv = ids[n]
            now_next = curv if last is None else last + inc
            want = max(m["identity"].get(n, {}).get("next", now_next), self.pre_next["id"].get(n, now_next), now_next)
            if want == now_next:
                continue
            seed = want - inc if last is not None else want
            self.run(f"DBCC CHECKIDENT (N'{qn(self.tgt)}.{qn(n)}', RESEED, {seed}) WITH NO_INFOMSGS;", n)

    def report(self):
        rep = self.rep
        rep.section("import 진행")
        for n in self.notes:
            rep.say("- " + n)
        rep.section("invalid 항목 — 다시 시도로 성공")
        rep.table(["단계", "객체", "파일", "성공한 시도"], [[x["stage"], x["label"], x["file"], x["success_try"]]
                                                   for x in self.retried], key="invalid_retried")
        rep.section("지운 확장 속성(export 에 없음)")
        rep.table(["표", "칸", "이름"], [[x["table"], x["column"] or "", x["name"]] for x in self.dropped_xprops],
                  key="dropped_xprops")
        rep.section("형식이 바뀐 칸(보관 값을 넣을 때 SQL Server 가 바꿔 넣음)")
        rep.table(["표", "칸", "전", "후"], [[x["table"], x["column"], x["before"], x["after"]] for x in self.type_changes],
                  key="type_changes")


def _seq_next(conn, schema):
    out = {}
    for n, cur, last, inc in conn.query(
            "SELECT name, CAST(current_value AS decimal(38,0)), CAST(last_used_value AS decimal(38,0)),"
            " CAST(increment AS decimal(38,0)) FROM sys.sequences WHERE schema_id = SCHEMA_ID(%s)", (schema,)):
        out[n] = int(cur) if last is None else int(cur) + int(inc)
    return out


def _drop_kind(mod):
    return {"view": "VIEW", "function": "FUNCTION", "procedure": "PROCEDURE", "trigger": "TRIGGER"}[mod["kind"]]


def _safe(n):
    from .util import safe_name
    return safe_name(n)


def schema_exists_in(conn, schema):
    return schema_exists(conn, schema)
