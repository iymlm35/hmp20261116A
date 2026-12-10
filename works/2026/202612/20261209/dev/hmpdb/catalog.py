"""Catalog -> object model, dependency order, next values (plan 5-3, 3-1)."""
import re

from .sqltext import protected_ranges
from .util import SqlError, Stop, qn

MODULE_TYPES = {"V": "view", "FN": "function", "IF": "function", "TF": "function", "P": "procedure", "TR": "trigger"}
MODULE_DIR = {"view": "views", "function": "functions", "procedure": "procedures", "trigger": "triggers"}
UNSUPPORTED_OBJECT_TYPES = ("AF", "FS", "FT", "PC", "TA", "X", "SN", "ET", "PG", "EC")


def _i(v):
    return None if v is None else int(v)


def load(conn, schema):
    """Read the schema's catalog into plain dicts. Raises Stop on unsupported features."""
    p = (schema,)
    cat = {"schema": schema, "tables": {}, "sequences": {}, "types": {}, "modules": {}, "xprops": []}

    unsup = conn.query(
        "SELECT o.type, o.name FROM sys.objects o WHERE o.schema_id = SCHEMA_ID(%s) AND o.type IN ("
        + ",".join("'%s'" % t for t in UNSUPPORTED_OBJECT_TYPES) + ") ORDER BY o.name", p)
    if unsup:
        raise Stop("지원하지 않는 객체: " + ", ".join(f"{n}({t.strip()})" for t, n in unsup))
    feats = conn.query(
        "SELECT t.name FROM sys.tables t WHERE t.schema_id = SCHEMA_ID(%s) AND (t.is_memory_optimized = 1"
        " OR t.temporal_type <> 0 OR t.is_external = 1 OR t.is_node = 1 OR t.is_edge = 1 OR t.is_filetable = 1)", p)
    if feats:
        raise Stop("지원하지 않는 표 종류(메모리 최적화·임시·외부·그래프·파일 표): " + ", ".join(r[0] for r in feats))
    comp = conn.query(
        "SELECT DISTINCT t.name FROM sys.partitions pa JOIN sys.tables t ON t.object_id = pa.object_id"
        " WHERE t.schema_id = SCHEMA_ID(%s) AND (pa.data_compression <> 0 OR pa.partition_number > 1)", p)
    if comp:
        raise Stop("지원하지 않는 저장 방식(압축·분할): " + ", ".join(r[0] for r in comp))

    for oid, name, rows in conn.query(
            "SELECT t.object_id, t.name, (SELECT SUM(pa.rows) FROM sys.partitions pa WHERE pa.object_id = t.object_id"
            " AND pa.index_id IN (0, 1)) FROM sys.tables t WHERE t.schema_id = SCHEMA_ID(%s)", p):
        cat["tables"][name] = {"object_id": oid, "name": name, "rows": int(rows or 0), "columns": [],
                               "indexes": [], "checks": [], "fks": [], "triggers": []}
    by_id = {t["object_id"]: t for t in cat["tables"].values()}

    for r in conn.query(
            "SELECT c.object_id, c.column_id, c.name, st.name, ut.name, ut.is_user_defined, SCHEMA_NAME(ut.schema_id),"
            " c.max_length, c.precision, c.scale, c.is_nullable, c.collation_name, c.is_identity,"
            " CAST(ic.seed_value AS decimal(38,0)), CAST(ic.increment_value AS decimal(38,0)),"
            " CAST(ic.last_value AS decimal(38,0)), c.is_computed, cc.definition, cc.is_persisted,"
            " dc.name, dc.definition, dc.is_system_named, c.is_rowguidcol, c.is_sparse, c.is_column_set,"
            " c.generated_always_type, c.encryption_type, c.is_hidden, c.is_filestream"
            " FROM sys.columns c JOIN sys.tables t ON t.object_id = c.object_id"
            " JOIN sys.types ut ON ut.user_type_id = c.user_type_id"
            " JOIN sys.types st ON st.user_type_id = c.system_type_id"
            " LEFT JOIN sys.identity_columns ic ON ic.object_id = c.object_id AND ic.column_id = c.column_id"
            " LEFT JOIN sys.computed_columns cc ON cc.object_id = c.object_id AND cc.column_id = c.column_id"
            " LEFT JOIN sys.default_constraints dc ON dc.object_id = c.default_object_id"
            " WHERE t.schema_id = SCHEMA_ID(%s)", p):
        t = by_id[r[0]]
        if r[24] or r[25] or r[26] is not None or r[27] or r[28]:
            raise Stop(f"지원하지 않는 칸 속성(열 집합·생성·암호화·숨김·FILESTREAM): {t['name']}.{r[2]}")
        t["columns"].append({
            "column_id": r[1], "name": r[2], "base_type": r[3], "type_name": r[4], "user_type": bool(r[5]),
            "type_schema": r[6], "max_length": r[7], "precision": r[8], "scale": r[9], "nullable": bool(r[10]),
            "collation": r[11], "identity": bool(r[12]), "seed": _i(r[13]), "increment": _i(r[14]),
            "last_value": _i(r[15]), "computed": bool(r[16]), "computed_def": r[17], "persisted": bool(r[18]),
            "default_name": r[19], "default_def": r[20], "default_system_named": bool(r[21]) if r[19] else None,
            "rowguidcol": bool(r[22]), "sparse": bool(r[23])})
    for t in cat["tables"].values():
        t["columns"].sort(key=lambda c: c["column_id"])

    idx = {}
    for r in conn.query(
            "SELECT i.object_id, i.index_id, i.name, i.type, i.is_unique, i.is_primary_key, i.is_unique_constraint,"
            " i.has_filter, i.filter_definition, i.fill_factor, i.is_padded, i.ignore_dup_key, i.allow_row_locks,"
            " i.allow_page_locks, ds.type, kc.is_system_named, i.is_disabled"
            " FROM sys.indexes i JOIN sys.tables t ON t.object_id = i.object_id"
            " LEFT JOIN sys.data_spaces ds ON ds.data_space_id = i.data_space_id"
            " LEFT JOIN sys.key_constraints kc ON kc.parent_object_id = i.object_id AND kc.unique_index_id = i.index_id"
            " WHERE t.schema_id = SCHEMA_ID(%s) AND i.type > 0 AND i.is_hypothetical = 0", p):
        t = by_id[r[0]]
        if r[3] not in (1, 2):
            raise Stop(f"지원하지 않는 인덱스 종류(type {r[3]}): {t['name']}.{r[2]}")
        if r[14] and r[14].strip() != "FG":
            raise Stop(f"지원하지 않는 저장 위치(분할 등): {t['name']}.{r[2]}")
        if r[16]:
            raise Stop(f"지원하지 않음 — 꺼진 인덱스: {t['name']}.{r[2]}")
        d = {"index_id": r[1], "name": r[2], "clustered": r[3] == 1, "unique": bool(r[4]), "pk": bool(r[5]),
             "uq": bool(r[6]), "filter": r[8] if r[7] else None, "fill_factor": r[9], "padded": bool(r[10]),
             "ignore_dup_key": bool(r[11]), "row_locks": bool(r[12]), "page_locks": bool(r[13]),
             "system_named": bool(r[15]) if (r[5] or r[6]) else False, "keys": [], "includes": []}
        idx[(r[0], r[1])] = d
        t["indexes"].append(d)
    for r in conn.query(
            "SELECT ic.object_id, ic.index_id, ic.key_ordinal, ic.is_descending_key, ic.is_included_column,"
            " ic.index_column_id, c.name, c.column_id"
            " FROM sys.index_columns ic JOIN sys.tables t ON t.object_id = ic.object_id"
            " JOIN sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id"
            " WHERE t.schema_id = SCHEMA_ID(%s)", p):
        d = idx.get((r[0], r[1]))
        if d is None:
            continue
        if r[4]:
            d["includes"].append((r[5], r[6]))
        elif r[2] > 0:
            d["keys"].append((r[2], r[6], bool(r[3]), r[7]))
    for d in idx.values():
        d["keys"] = [(n, desc, cid) for _, n, desc, cid in sorted(d["keys"])]
        d["includes"] = [n for _, n in sorted(d["includes"])]

    for r in conn.query(
            "SELECT cc.parent_object_id, cc.name, cc.definition, cc.is_disabled, cc.is_not_trusted,"
            " cc.is_system_named, cc.is_not_for_replication, cc.parent_column_id"
            " FROM sys.check_constraints cc WHERE cc.schema_id = SCHEMA_ID(%s)", p):
        by_id[r[0]]["checks"].append({"name": r[1], "definition": r[2], "disabled": bool(r[3]),
                                      "untrusted": bool(r[4]), "system_named": bool(r[5]),
                                      "not_for_replication": bool(r[6]), "parent_column_id": r[7]})

    fks = {}
    for r in conn.query(
            "SELECT fk.object_id, fk.parent_object_id, fk.name, SCHEMA_NAME(rt.schema_id), rt.name,"
            " fk.delete_referential_action_desc, fk.update_referential_action_desc, fk.is_disabled,"
            " fk.is_not_trusted, fk.is_not_for_replication, fk.is_system_named"
            " FROM sys.foreign_keys fk JOIN sys.tables rt ON rt.object_id = fk.referenced_object_id"
            " WHERE fk.schema_id = SCHEMA_ID(%s)", p):
        d = {"name": r[2], "ref_schema": r[3], "ref_table": r[4], "on_delete": r[5], "on_update": r[6],
             "disabled": bool(r[7]), "untrusted": bool(r[8]), "not_for_replication": bool(r[9]),
             "system_named": bool(r[10]), "cols": []}
        fks[r[0]] = d
        by_id[r[1]]["fks"].append(d)
    for r in conn.query(
            "SELECT fkc.constraint_object_id, fkc.constraint_column_id, pc.name, rc.name"
            " FROM sys.foreign_key_columns fkc JOIN sys.foreign_keys fk ON fk.object_id = fkc.constraint_object_id"
            " JOIN sys.columns pc ON pc.object_id = fkc.parent_object_id AND pc.column_id = fkc.parent_column_id"
            " JOIN sys.columns rc ON rc.object_id = fkc.referenced_object_id AND rc.column_id = fkc.referenced_column_id"
            " WHERE fk.schema_id = SCHEMA_ID(%s)", p):
        fks[r[0]]["cols"].append((r[1], r[2], r[3]))
    for d in fks.values():
        d["cols"] = [(a, b) for _, a, b in sorted(d["cols"])]

    for r in conn.query(
            "SELECT s.name, TYPE_NAME(s.user_type_id), s.precision, s.scale, CAST(s.increment AS decimal(38,0)),"
            " CAST(s.minimum_value AS decimal(38,0)), CAST(s.maximum_value AS decimal(38,0)), s.is_cycling,"
            " s.is_cached, s.cache_size, CAST(s.current_value AS decimal(38,0)),"
            " CAST(s.last_used_value AS decimal(38,0)), CAST(s.start_value AS decimal(38,0))"
            " FROM sys.sequences s WHERE s.schema_id = SCHEMA_ID(%s)", p):
        inc = _i(r[4])
        cur, last = _i(r[10]), _i(r[11])
        cat["sequences"][r[0]] = {
            "name": r[0], "type": r[1], "precision": r[2], "scale": r[3], "increment": inc,
            "min": _i(r[5]), "max": _i(r[6]), "cycle": bool(r[7]), "cached": bool(r[8]), "cache_size": r[9],
            "start": _i(r[12]), "next": cur if last is None else cur + inc}

    for r in conn.query(
            "SELECT t.name, st.name, t.max_length, t.precision, t.scale, t.is_nullable, t.is_table_type, t.collation_name"
            " FROM sys.types t JOIN sys.types st ON st.user_type_id = t.system_type_id"
            " WHERE t.is_user_defined = 1 AND t.schema_id = SCHEMA_ID(%s)", p):
        if r[6]:
            raise Stop(f"지원하지 않는 객체: 표 형식 {r[0]}")
        cat["types"][r[0]] = {"name": r[0], "base_type": r[1], "max_length": r[2], "precision": r[3],
                              "scale": r[4], "nullable": bool(r[5]), "collation": r[7]}

    for r in conn.query(
            "SELECT o.object_id, o.name, o.type, m.definition, m.uses_ansi_nulls, m.uses_quoted_identifier,"
            " m.is_schema_bound, tr.parent_id, tr.is_disabled, OBJECT_NAME(tr.parent_id),"
            " m.execute_as_principal_id, m.uses_native_compilation"
            " FROM sys.objects o JOIN sys.sql_modules m ON m.object_id = o.object_id"
            " LEFT JOIN sys.triggers tr ON tr.object_id = o.object_id"
            " WHERE o.schema_id = SCHEMA_ID(%s) AND o.type IN ('V','FN','IF','TF','P','TR')", p):
        if r[3] is None:
            raise Stop(f"모듈 정의를 읽지 못함(암호화 또는 권한): {r[1]}")
        if r[11]:
            raise Stop(f"지원하지 않는 모듈(네이티브 컴파일): {r[1]}")
        kind = MODULE_TYPES[r[2].strip()]
        cat["modules"][r[1]] = {"object_id": r[0], "name": r[1], "type": r[2].strip(), "kind": kind,
                                "definition": r[3], "ansi_nulls": bool(r[4]), "quoted_identifier": bool(r[5]),
                                "schema_bound": bool(r[6]), "parent": r[9], "disabled": bool(r[8]) if r[7] else False}
        if kind == "trigger" and r[9] in cat["tables"]:
            cat["tables"][r[9]]["triggers"].append(r[1])

    for r in conn.query(
            "SELECT o.name, ep.minor_id, c.name, ep.name, CAST(ep.value AS nvarchar(max)),"
            " CAST(SQL_VARIANT_PROPERTY(ep.value, 'BaseType') AS nvarchar(128))"
            " FROM sys.extended_properties ep JOIN sys.tables o ON o.object_id = ep.major_id"
            " LEFT JOIN sys.columns c ON c.object_id = ep.major_id AND c.column_id = ep.minor_id"
            " WHERE ep.class = 1 AND o.schema_id = SCHEMA_ID(%s)", p):
        if r[5] not in (None, "nvarchar", "varchar"):
            raise Stop(f"지원하지 않는 확장 속성 값 형식({r[5]}): {r[0]}.{r[2] or ''} {r[3]}")
        cat["xprops"].append({"table": r[0], "column": r[2] if r[1] else None, "name": r[3], "value": r[4]})
    cat["xprops"].sort(key=lambda x: (x["table"], x["column"] or "", x["name"]))

    identity_next(conn, schema, cat)
    return cat


def identity_next(conn, schema, cat):
    """IDENTITY next value per table (plan 3-1)."""
    for t in cat["tables"].values():
        t["identity"] = None
    for name, last, inc, cur, seed in conn.query(
            "SELECT t.name, CAST(ic.last_value AS decimal(38,0)), CAST(ic.increment_value AS decimal(38,0)),"
            " CAST(IDENT_CURRENT(QUOTENAME(SCHEMA_NAME(t.schema_id)) + N'.' + QUOTENAME(t.name)) AS decimal(38,0)),"
            " CAST(ic.seed_value AS decimal(38,0))"
            " FROM sys.identity_columns ic JOIN sys.tables t ON t.object_id = ic.object_id"
            " WHERE t.schema_id = SCHEMA_ID(%s)", (schema,)):
        last, inc, cur = _i(last), _i(inc), _i(cur)
        cat["tables"][name]["identity"] = {"next": cur if last is None else last + inc,
                                           "used": last is not None, "increment": inc}


def object_counts(conn, schema):
    """Independent per-table counts from the catalog, for V1 (plan 6-3)."""
    p = (schema,)
    per = {}

    def add(table, key, n):
        per.setdefault(table, {}).setdefault(key, 0)
        per[table][key] += n

    for typ, parent, n in conn.query(
            "SELECT o.type, OBJECT_NAME(o.parent_object_id), COUNT(*) FROM sys.objects o"
            " WHERE o.schema_id = SCHEMA_ID(%s) AND o.type IN ('PK','UQ','F','C','D','TR')"
            " GROUP BY o.type, OBJECT_NAME(o.parent_object_id)", p):
        add(parent, {"PK": "pk", "UQ": "uq", "F": "fk", "C": "check", "D": "default", "TR": "trigger"}[typ.strip()], n)
    for name, n in conn.query(
            "SELECT t.name, COUNT(*) FROM sys.columns c JOIN sys.tables t ON t.object_id = c.object_id"
            " WHERE t.schema_id = SCHEMA_ID(%s) GROUP BY t.name", p):
        add(name, "column", n)
        add(name, "table", 1)
    for name, n in conn.query(
            "SELECT t.name, COUNT(*) FROM sys.indexes i JOIN sys.tables t ON t.object_id = i.object_id"
            " WHERE t.schema_id = SCHEMA_ID(%s) AND i.type > 0 AND i.is_primary_key = 0"
            " AND i.is_unique_constraint = 0 AND i.is_hypothetical = 0 GROUP BY t.name", p):
        add(name, "index", n)
    for name, n in conn.query(
            "SELECT o.name, COUNT(*) FROM sys.extended_properties ep JOIN sys.tables o ON o.object_id = ep.major_id"
            " WHERE ep.class = 1 AND o.schema_id = SCHEMA_ID(%s) GROUP BY o.name", p):
        add(name, "xprop", n)
    other = {}
    for typ, n in conn.query(
            "SELECT o.type, COUNT(*) FROM sys.objects o WHERE o.schema_id = SCHEMA_ID(%s)"
            " AND o.type IN ('V','FN','IF','TF','P','SO') GROUP BY o.type", p):
        other[{"V": "view", "FN": "function_scalar", "IF": "function_inline", "TF": "function_table",
               "P": "procedure", "SO": "sequence"}[typ.strip()]] = n
    other["type"] = conn.scalar("SELECT COUNT(*) FROM sys.types WHERE is_user_defined = 1 AND schema_id = SCHEMA_ID(%s)", p)
    return per, other


# ---- dependencies ------------------------------------------------------------

def _refs_by_text(text, names):
    """Fallback: names (in this schema) appearing as identifiers outside literals/comments."""
    chars = list(text)
    for s, e, k in protected_ranges(text):
        if k in ("str", "comment"):
            for x in range(s, e):
                chars[x] = " "
    code = "".join(chars)
    found = set()
    for tok in re.findall(r"\[((?:[^\]]|\]\])+)\]|([A-Za-z_@#][\w@#$]*)", code):
        n = (tok[0].replace("]]", "]") if tok[0] else tok[1])
        if n in names:
            found.add(n)
    return found


def dependencies(conn, schema, cat):
    """Per-object references within the schema via sys.dm_sql_referenced_entities (plan 5-3).
    Tables are only asked when a DEFAULT/CHECK/computed definition mentions this schema."""
    names = set(cat["modules"]) | set(cat["tables"]) | set(cat["sequences"]) | set(cat["types"])
    deps = {}
    targets = list(cat["modules"])
    for t in cat["tables"].values():
        texts = [c["default_def"] or "" for c in t["columns"]] + [c["computed_def"] or "" for c in t["columns"]]
        texts += [ck["definition"] for ck in t["checks"]]
        if any(schema.lower() + "]." in x.lower() or schema.lower() + "." in x.lower() for x in texts):
            targets.append(t["name"])
    for name in sorted(set(targets)):
        try:
            rows = conn.query(
                "SELECT DISTINCT referenced_schema_name, referenced_entity_name"
                " FROM sys.dm_sql_referenced_entities(%s, 'OBJECT')", (qn(schema) + "." + qn(name),))
            refs = {r[1] for r in rows if r[1] and (r[0] is None or r[0].lower() == schema.lower()) and r[1] in names}
        except SqlError as e:
            if e.is_permission:
                raise
            if name in cat["modules"]:
                text = cat["modules"][name]["definition"]
            else:
                t = cat["tables"][name]
                text = " ".join([c["default_def"] or "" for c in t["columns"]] +
                                [c["computed_def"] or "" for c in t["columns"]] + [ck["definition"] for ck in t["checks"]])
            refs = _refs_by_text(text, names)
        refs.discard(name)
        deps[name] = sorted(refs)
    return deps


def dependency_order(cat, deps):
    """Modules in dependency order (Kahn, ties by name). Functions used by table DEFAULT/CHECK
    are listed separately as 'table_functions' (created before tables, plan 6-1 3)."""
    mods = sorted(cat["modules"])
    mod_set = set(mods)
    edges = {m: [d for d in deps.get(m, []) if d in mod_set] for m in mods}
    order, done = [], set()
    remaining = set(mods)
    while remaining:
        ready = sorted(m for m in remaining if all(d in done for d in edges[m]))
        if not ready:  # cycle: take by name
            ready = [sorted(remaining)[0]]
        for m in ready:
            order.append(m)
            done.add(m)
            remaining.discard(m)
    table_funcs = set()
    for t in cat["tables"]:
        for d in deps.get(t, []):
            if d in mod_set and cat["modules"][d]["kind"] == "function":
                table_funcs.add(d)
    # include functions those functions need
    changed = True
    while changed:
        changed = False
        for f in list(table_funcs):
            for d in edges.get(f, []):
                if d not in table_funcs and cat["modules"][d]["kind"] in ("function", "view"):
                    table_funcs.add(d)
                    changed = True
    return order, [m for m in order if m in table_funcs]
