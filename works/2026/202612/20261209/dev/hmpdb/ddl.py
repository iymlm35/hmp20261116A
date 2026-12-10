"""Object model -> deterministic CREATE statements, one file per object (plan 3-1).

All texts use CRLF. `label` is the schema name written in the files (export: the source schema;
V2 regenerates the target with the source name so hashes are comparable)."""
from .catalog import MODULE_DIR
from .sqltext import module_file_definition
from .util import qn

NL = "\r\n"
GO = "GO" + NL


def type_sql(col, src_schema, label):
    if col["user_type"]:
        sch = label if col["type_schema"] == src_schema else col["type_schema"]
        return qn(sch) + "." + qn(col["type_name"])
    return base_type_sql(col["base_type"], col["max_length"], col["precision"], col["scale"])


def base_type_sql(b, max_length, precision, scale):
    if b in ("nvarchar", "nchar"):
        return f"{b}({'max' if max_length == -1 else max_length // 2})"
    if b in ("varchar", "char", "varbinary", "binary"):
        return f"{b}({'max' if max_length == -1 else max_length})"
    if b in ("decimal", "numeric"):
        return f"{b}({precision},{scale})"
    if b in ("datetime2", "time", "datetimeoffset"):
        return f"{b}({scale})"
    if b == "float":
        return "float" if precision == 53 else f"float({precision})"
    return b


def column_sql(col, src_schema, label):
    if col["computed"]:
        s = f"{qn(col['name'])} AS {col['computed_def']}"
        if col["persisted"]:
            s += " PERSISTED"
            if not col["nullable"]:
                s += " NOT NULL"
        return s
    s = f"{qn(col['name'])} {type_sql(col, src_schema, label)}"
    if col["collation"]:
        s += f" COLLATE {col['collation']}"
    if col["sparse"]:
        s += " SPARSE"
    if col["identity"]:
        s += f" IDENTITY({col['seed']},{col['increment']})"
    if col["rowguidcol"]:
        s += " ROWGUIDCOL"
    s += " NULL" if col["nullable"] else " NOT NULL"
    if col["default_def"] is not None:
        if not col["default_system_named"]:
            s += f" CONSTRAINT {qn(col['default_name'])}"
        s += f" DEFAULT {col['default_def']}"
    return s


def _keys(keys):
    return ", ".join(f"{qn(n)} {'DESC' if desc else 'ASC'}" for n, desc, _ in keys)


def _with(ix):
    opts = []
    if ix["fill_factor"] not in (0, 100):
        opts.append(f"FILLFACTOR = {ix['fill_factor']}")
    if ix["padded"]:
        opts.append("PAD_INDEX = ON")
    if ix["ignore_dup_key"]:
        opts.append("IGNORE_DUP_KEY = ON")
    if not ix["row_locks"]:
        opts.append("ALLOW_ROW_LOCKS = OFF")
    if not ix["page_locks"]:
        opts.append("ALLOW_PAGE_LOCKS = OFF")
    return f" WITH ({', '.join(opts)})" if opts else ""


def _first_col(ix):
    return ix["keys"][0][2] if ix["keys"] else 0


def table_file(t, src_schema, label):
    """tables/<t>.sql: CREATE TABLE (columns in column_id order, defaults, PK/UQ, trusted CHECK) + indexes."""
    counts = {"table": 1, "column": len(t["columns"]), "default": 0, "pk": 0, "uq": 0, "check": 0, "index": 0}
    lines = [column_sql(c, src_schema, label) for c in t["columns"]]
    counts["default"] = sum(1 for c in t["columns"] if c["default_def"] is not None)
    cons = []  # (named?, sort key, sql)
    for ix in t["indexes"]:
        if not (ix["pk"] or ix["uq"]):
            continue
        kind = "PRIMARY KEY" if ix["pk"] else "UNIQUE"
        counts["pk" if ix["pk"] else "uq"] += 1
        body = f"{kind} {'CLUSTERED' if ix['clustered'] else 'NONCLUSTERED'} ({_keys(ix['keys'])}){_with(ix)}"
        if ix["system_named"]:
            cons.append((1, (0 if ix["pk"] else 1, _first_col(ix), body), body))
        else:
            cons.append((0, (ix["name"],), f"CONSTRAINT {qn(ix['name'])} {body}"))
    for ck in t["checks"]:
        if ck["untrusted"] or ck["disabled"]:
            continue
        counts["check"] += 1
        body = f"CHECK{' NOT FOR REPLICATION' if ck['not_for_replication'] else ''} {ck['definition']}"
        if ck["system_named"]:
            cons.append((1, (2, ck["parent_column_id"] or 0, ck["definition"]), body))
        else:
            cons.append((0, (ck["name"],), f"CONSTRAINT {qn(ck['name'])} {body}"))
    cons.sort(key=lambda x: (x[0], x[1]))
    lines += [c[2] for c in cons]
    full = qn(label) + "." + qn(t["name"])
    text = f"CREATE TABLE {full} ({NL}    " + f",{NL}    ".join(lines) + f"{NL});{NL}" + GO
    for ix in sorted((i for i in t["indexes"] if not (i["pk"] or i["uq"])), key=lambda i: i["name"]):
        counts["index"] += 1
        s = (f"CREATE {'UNIQUE ' if ix['unique'] else ''}{'CLUSTERED' if ix['clustered'] else 'NONCLUSTERED'}"
             f" INDEX {qn(ix['name'])} ON {full} ({_keys(ix['keys'])})")
        if ix["includes"]:
            s += " INCLUDE (" + ", ".join(qn(n) for n in ix["includes"]) + ")"
        if ix["filter"]:
            s += f" WHERE {ix['filter']}"
        s += _with(ix) + ";" + NL
        text += s + GO
    return text, counts


def fk_file(t, src_schema, label):
    """foreign_keys/<t>.sql: FKs and untrusted/disabled CHECKs in their original state (plan 3-1)."""
    full = qn(label) + "." + qn(t["name"])
    items = []
    counts = {"fk": 0, "check": 0}
    for fk in t["fks"]:
        counts["fk"] += 1
        ref_s = label if fk["ref_schema"] == src_schema else fk["ref_schema"]
        body = (f"FOREIGN KEY ({', '.join(qn(a) for a, _ in fk['cols'])}) REFERENCES {qn(ref_s)}.{qn(fk['ref_table'])}"
                f" ({', '.join(qn(b) for _, b in fk['cols'])})")
        if fk["on_delete"] != "NO_ACTION":
            body += " ON DELETE " + fk["on_delete"].replace("_", " ")
        if fk["on_update"] != "NO_ACTION":
            body += " ON UPDATE " + fk["on_update"].replace("_", " ")
        if fk["not_for_replication"]:
            body += " NOT FOR REPLICATION"
        named = not fk["system_named"] or fk["disabled"]  # a disabled FK needs its name for NOCHECK
        items.append((0 if named else 1, (fk["name"],) if named else (fk["cols"][0][0], fk["ref_table"], body),
                      fk["name"] if named else None, body, fk["untrusted"] or fk["disabled"], fk["disabled"]))
    for ck in t["checks"]:
        if not (ck["untrusted"] or ck["disabled"]):
            continue
        counts["check"] += 1
        body = f"CHECK{' NOT FOR REPLICATION' if ck['not_for_replication'] else ''} {ck['definition']}"
        named = not ck["system_named"] or ck["disabled"]
        items.append((0 if named else 1, (ck["name"],) if named else ("~", ck["definition"], body),
                      ck["name"] if named else None, body, True, ck["disabled"]))
    if not items:
        return None, counts
    items.sort(key=lambda x: (x[0], x[1]))
    text = ""
    for _, _, name, body, nocheck, disabled in items:
        con = f"CONSTRAINT {qn(name)} " if name else ""
        text += f"ALTER TABLE {full} WITH {'NOCHECK' if nocheck else 'CHECK'} ADD {con}{body};{NL}" + GO
        if disabled:
            text += f"ALTER TABLE {full} NOCHECK CONSTRAINT {qn(name)};{NL}" + GO
    return text, counts


def sequence_def(s):
    typ = s["type"]
    if typ in ("decimal", "numeric"):
        typ = f"{typ}({s['precision']},{s['scale']})"
    cache = "NO CACHE" if not s["cached"] else ("CACHE" if s["cache_size"] is None else f"CACHE {s['cache_size']}")
    return (f"AS {typ} INCREMENT BY {s['increment']} MINVALUE {s['min']} MAXVALUE {s['max']}"
            f" {'CYCLE' if s['cycle'] else 'NO CYCLE'} {cache}")


def sequence_file(s, label):
    return f"CREATE SEQUENCE {qn(label)}.{qn(s['name'])} {sequence_def(s)};{NL}" + GO


def type_def(ty):
    base = base_type_sql(ty["base_type"], ty["max_length"], ty["precision"], ty["scale"])
    return f"{base} {'NULL' if ty['nullable'] else 'NOT NULL'}"


def type_file(ty, label):
    return f"CREATE TYPE {qn(label)}.{qn(ty['name'])} FROM {type_def(ty)};{NL}" + GO


def module_file(m, label):
    """SET x2 -> GO -> CREATE OR ALTER definition -> CRLF -> GO (plan 3-1)."""
    text = (f"SET ANSI_NULLS {'ON' if m['ansi_nulls'] else 'OFF'}{NL}"
            f"SET QUOTED_IDENTIFIER {'ON' if m['quoted_identifier'] else 'OFF'}{NL}" + GO
            + module_file_definition(m["definition"]) + NL + GO)
    if m["kind"] == "trigger" and m["disabled"]:
        text += f"DISABLE TRIGGER {qn(label)}.{qn(m['name'])} ON {qn(label)}.{qn(m['parent'])};{NL}" + GO
    return text


def module_path(m):
    return f"schema/{MODULE_DIR[m['kind']]}/{m['name']}.sql"


def nstr(s):
    return "N'" + s.replace("'", "''") + "'"


def xprop_stmt(x, label, proc="sp_addextendedproperty"):
    s = (f"EXEC sys.{proc} @name = {nstr(x['name'])}, @value = {nstr(x['value'] or '')},"
         f" @level0type = N'SCHEMA', @level0name = {nstr(label)}, @level1type = N'TABLE', @level1name = {nstr(x['table'])}")
    if x["column"]:
        s += f", @level2type = N'COLUMN', @level2name = {nstr(x['column'])}"
    return s + ";"


def xprops_file(xprops, label):
    return "".join(xprop_stmt(x, label) + NL for x in xprops) + GO


def schema_file(label):
    return f"CREATE SCHEMA {qn(label)};{NL}" + GO


def parse_xprops(text):
    """Parse extended_properties.sql back to dicts (literal-aware)."""
    import re
    from .sqltext import code_only, protected_ranges
    out = []
    starts = [m.start() for m in re.finditer(r"\bEXEC\b", code_only(text))] + [len(text)]
    lits = [(s, text[s + 1:e - 1].replace("''", "'")) for s, e, k in protected_ranges(text) if k == "str"]
    for a, b in zip(starts, starts[1:]):
        v = [x for s, x in lits if a <= s < b]
        # name, value, 'SCHEMA', schema, 'TABLE', table, ['COLUMN', column]
        out.append({"table": v[5], "column": v[7] if len(v) > 7 else None, "name": v[0], "value": v[1]})
    return out
