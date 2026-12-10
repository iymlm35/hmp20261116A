"""Connections: identity check, read-only enforcement, explicit transactions (plan 5-3, 6-1).

Both kinds open pymssql with autocommit=True; the write connection sends BEGIN/SAVE/COMMIT itself
(pymssql's implicit BEGIN would make @@TRANCOUNT 2 so the tool's COMMIT would not commit).
"""
import pymssql

from .sqltext import check_select_only
from .util import SqlError, Stop


def _err(e, sql=None):
    num, msg = None, str(e)
    if e.args:
        if isinstance(e.args[0], int):
            num = e.args[0]
            if len(e.args) > 1:
                m = e.args[1]
                msg = m.decode("utf-8", "replace") if isinstance(m, (bytes, bytearray)) else str(m)
    if msg:
        # strip DB-Lib tail
        cut = msg.find("DB-Lib error message")
        if cut > 0:
            msg = msg[:cut].strip()
    return SqlError(num if num is not None else -1, msg.strip(), sql)


class Conn:
    def __init__(self, cfg, password, readonly, label=""):
        self.readonly = readonly
        self.label = label
        self.sent = []          # every statement sent (T6 checks the read-only connection)
        self.hooks = None
        try:
            self.c = pymssql.connect(server=cfg.host, port=cfg.port, user=cfg.user, password=password,
                                     database=cfg.database, autocommit=True, login_timeout=20,
                                     appname="hmpdb", charset="UTF-8")
        except pymssql.Error as e:
            se = _err(e)
            raise Stop(f"접속 실패({cfg.host}:{cfg.port} / {cfg.database}): {se.message} — 주소·포트·계정을 확인하세요")
        self.cur = self.c.cursor()

    # ---- reading -------------------------------------------------------
    def _send(self, sql):
        if self.readonly:
            check_select_only(sql)
        self.sent.append(sql)

    def query(self, sql, params=None):
        self._send(sql)
        try:
            self.cur.execute(sql, params) if params is not None else self.cur.execute(sql)
            rows = self.cur.fetchall()
            while self.cur.nextset():
                self.cur.fetchall()
            return rows
        except pymssql.Error as e:
            raise _err(e, sql)

    def query_iter(self, sql, params=None, batch=2000):
        self._send(sql)
        try:
            self.cur.execute(sql, params) if params is not None else self.cur.execute(sql)
            while True:
                rows = self.cur.fetchmany(batch)
                if not rows:
                    break
                for r in rows:
                    yield r
        except pymssql.Error as e:
            raise _err(e, sql)

    def scalar(self, sql, params=None):
        rows = self.query(sql, params)
        return rows[0][0] if rows else None

    # ---- writing -------------------------------------------------------
    def execute(self, sql):
        """Send one batch; drain every result set so no error is missed (plan 6-1)."""
        if self.readonly:
            check_select_only(sql)
        self.sent.append(sql)
        try:
            self.cur.execute(sql)
            while True:
                try:
                    if self.cur.description:
                        self.cur.fetchall()
                except pymssql.Error:
                    raise
                if not self.cur.nextset():
                    break
        except pymssql.Error as e:
            raise _err(e, sql)

    def trancount_state(self):
        r = self.query("SELECT @@TRANCOUNT, XACT_STATE()")
        return r[0][0], r[0][1]

    def close(self):
        try:
            self.c.close()
        except Exception:
            pass


def identity(conn):
    """Server identity values (plan 5-3)."""
    r = conn.query(
        "SELECT @@SERVERNAME, DB_NAME(), CAST(SERVERPROPERTY('ProductMajorVersion') AS int),"
        " CAST(SERVERPROPERTY('ProductVersion') AS nvarchar(50)), CAST(SERVERPROPERTY('Collation') AS nvarchar(128)),"
        " CAST(DATABASEPROPERTYEX(DB_NAME(), 'Collation') AS nvarchar(128)),"
        " (SELECT compatibility_level FROM sys.databases WHERE name = DB_NAME()),"
        " (SELECT collation_name FROM sys.databases WHERE name = 'tempdb'), SUSER_SNAME(), USER_NAME()")[0]
    return {"server": r[0], "database": r[1], "major": r[2], "version": r[3], "server_collation": r[4],
            "db_collation": r[5], "compat": r[6], "tempdb_collation": r[7], "login": r[8], "user": r[9]}


def check_identity(conn, cfg):
    ident = identity(conn)
    bad = []
    if ident["server"] != cfg.expect_server:
        bad.append(f"서버 이름 {ident['server']} ≠ expectServer {cfg.expect_server}")
    if ident["database"].lower() != cfg.database.lower():
        bad.append(f"DB {ident['database']} ≠ 설정 {cfg.database}")
    if ident["major"] != 16:
        bad.append(f"SQL Server 판 {ident['version']} — SQL Server 2022(판 16)만 지원")
    if bad:
        raise Stop("대상 확인 실패: " + " · ".join(bad))
    return ident


def has_perm(conn, securable, cls, perm):
    v = conn.scalar("SELECT HAS_PERMS_BY_NAME(%s, %s, %s)", (securable, cls, perm))
    return v == 1


def schema_exists(conn, schema):
    return conn.scalar("SELECT COUNT(*) FROM sys.schemas WHERE name = %s", (schema,)) == 1
