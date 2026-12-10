"""Unit checks without a database: rename, read-only check, literals, GO split, module header."""
import decimal
import os

import pytest

from hmpdb import data, ddl, rules as rules_mod
from hmpdb.sqltext import check_select_only, module_file_definition, normalize_module, rename_schema, split_go
from hmpdb.util import Stop

SRC, DST = "SRCX", "dst2"  # schema names are parameters, never fixed in the tool


def test_rename_identifiers_only():
    text = ("CREATE   VIEW [SRCX].[v] AS SELECT SESSION_CONTEXT(N'SRCX.lang') AS k, x.a -- SRCX.c\n"
            "FROM SRCX.t x JOIN [SRCX] . [u] y ON 1=1 /* [SRCX].z */")
    out = rename_schema(text, SRC, DST)
    assert "[dst2].[v]" in out and "dst2.t" in out and "[dst2] . [u]" in out
    assert "N'SRCX.lang'" in out and "-- SRCX.c" in out and "/* [SRCX].z */" in out


def test_rename_leftover_case_insensitive_stops():
    with pytest.raises(Stop):
        rename_schema("SELECT 1 FROM SRCX.t JOIN srcx.u ON 1=1", SRC, DST)


def test_rename_same_name_noop():
    t = "SELECT * FROM [SRCX].[t]"
    assert rename_schema(t, SRC, SRC) == t


def test_select_only():
    check_select_only("SELECT [update], [delete] FROM [S].[t] WHERE x = 'DROP TABLE y'")
    check_select_only("WITH a AS (SELECT 1 AS n) SELECT n FROM a")
    for bad in ("UPDATE t SET a = 1", "SELECT 1; DELETE FROM t", "SELECT * INTO #x FROM t",
                "EXEC sp_who", "SELECT 1 /* */ ; DROP TABLE t"):
        with pytest.raises(Stop):
            check_select_only(bad)


def test_literals():
    assert data.literal("nvarchar", "a'b") == "N'a''b'"
    assert data.literal("nvarchar", "a\nb") == "N'a'+NCHAR(10)+N'b'"
    assert data.literal("varchar", "\tx") == "CHAR(9)+'x'"
    assert data.literal("nvarchar", "") == "N''"
    long = "x" * 4000 + "\n" + "y"
    assert data.literal("nvarchar", long).startswith("CAST(N'" + "x" * 4000 + "' AS nvarchar(max))+NCHAR(10)")
    assert data.literal("varchar", "a" * 9000) == "'" + "a" * 9000 + "'"
    assert data.literal("bit", True) == "1"
    assert data.literal("decimal", decimal.Decimal("1E+2")) == "100"
    assert data.literal("float", 0.1) == "0.1"
    assert data.literal("varbinary", b"\x01\xab") == "0x01AB"
    assert data.literal("datetime2", "2026-12-10T01:02:03.1234567") == "'2026-12-10T01:02:03.1234567'"
    assert data.literal("int", None) == "NULL"


def test_unsupported_type_stops():
    t = {"name": "t", "columns": [{"name": "g", "base_type": "uniqueidentifier", "computed": False}]}
    with pytest.raises(Stop):
        data.check_supported(t)


def test_split_go_and_module_file():
    m = {"name": "v", "kind": "view", "ansi_nulls": True, "quoted_identifier": False,
         "definition": "-- c\r\nCREATE   VIEW x AS\nSELECT 'a\nb' AS s  \r\n\r\n", "parent": None, "disabled": False}
    text = ddl.module_file(m, SRC)
    b = split_go(text)
    assert b[0] == "SET ANSI_NULLS ON\r\nSET QUOTED_IDENTIFIER OFF"
    assert b[1] == "-- c\r\nCREATE OR ALTER VIEW x AS\r\nSELECT 'a\nb' AS s"
    assert normalize_module(b[1]) == normalize_module(m["definition"])
    assert module_file_definition("CREATE OR ALTER   PROCEDURE p AS SELECT 1").startswith("CREATE OR ALTER PROCEDURE")


def test_xprops_roundtrip():
    xs = [{"table": "t", "column": None, "name": "MS_Description", "value": "a'b\nc EXEC x"},
          {"table": "t", "column": "c", "name": "n", "value": ""}]
    assert ddl.parse_xprops(ddl.xprops_file(xs, SRC)) == xs


def test_rules_hash_key_stops(tmp_path):
    p = tmp_path / "r.yml"
    p.write_text("tables: {}\ncolumns:\n  hash: [\"a.b\"]\n", encoding="utf-8")
    with pytest.raises(Stop) as e:
        rules_mod.load(str(p))
    assert "columns.hash" in e.value.msg


def test_rules_order(tmp_path):
    (tmp_path / "types.csv").write_text("table,type_code\nlog_x,REF\nbig,REF\n", encoding="utf-8")
    p = tmp_path / "r.yml"
    p.write_text(
        "tables:\n  table_action: {big: structure_only}\n  types_file: types.csv\n"
        "  type_action: {REF: data, LOG: structure_only, BAK: exclude}\n"
        "  patterns:\n    - {match: [\"log_*\"], type: LOG}\n  unclassified: {action: data, max_rows: 10}\n"
        "columns:\n  omit: [\"*.password_hash\"]\n  auto_omit_patterns: [\"(?i)passw\"]\n  allow: [\"t.password_policy\"]\n",
        encoding="utf-8")
    r = rules_mod.load(str(p))
    assert r.table("big", 0) == ("structure_only", "table_action")
    assert r.table("log_x", 0) == ("data", "list")          # list beats pattern
    assert r.table("log_y", 0) == ("structure_only", "pattern")
    assert r.table("new", 5) == ("data", "unclassified")
    assert r.table("new", 11) == ("structure_only", "unclassified")
    assert r.column("t", "password_hash") == "omit"
    assert r.column("t", "password_policy") == "keep"
    assert r.column("u", "password_policy") == "auto"


def test_rules_personal_marked_not_omitted():
    """Personal data columns are exported and only marked (2026-12-10); secrets are still omitted."""
    here = os.path.dirname(os.path.abspath(__file__))
    r = rules_mod.load(os.path.join(here, "..", "examples", "HMP.rules.yml"))
    for t, c in (("partner_ext", "rdrtr_rsdn_no"), ("partner_ext", "rdrtr_mp_no"), ("partner_ext", "chg_psn_mp"),
                 ("partner_ext", "rdrtr_addr1"), ("partner_ext", "rdrtr_zpcd"), ("member", "email"),
                 ("employee", "birth_date"), ("partner_bank_account", "account_no_enc")):
        assert r.column(t, c) == "keep" and r.personal(c), (t, c)
    for t, c, h in (("datasource", "db_password", "omit"), ("external_api_key", "api_key", "auto"),
                    ("ACT_ID_TOKEN", "TOKEN_VALUE_", "auto")):
        assert r.column(t, c) == h and not r.personal(c), (t, c)
    assert not r.personal("mobile_mode") and not r.personal("address")
    assert "personal_patterns" in r.columns_rules()
