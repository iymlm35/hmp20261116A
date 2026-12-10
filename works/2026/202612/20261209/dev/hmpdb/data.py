"""Deterministic data export: literals, PK order, hash buckets (plan 3-2)."""
import hashlib
import os

from .util import BOM, Stop, qn, sha256_file

SUPPORTED = {"nvarchar", "nchar", "varchar", "char", "int", "bigint", "smallint", "tinyint", "bit",
             "datetime2", "datetime", "date", "decimal", "numeric", "float", "varbinary"}


def check_supported(t):
    for c in t["columns"]:
        if not c["computed"] and c["base_type"] not in SUPPORTED:
            raise Stop(f"지원하지 않는 칸 형식: {t['name']}.{c['name']} ({c['base_type']}) — 이 표의 데이터를 쓰기 전에 멈춤")


def select_expr(c):
    b, n = c["base_type"], qn(c["name"])
    if b == "datetime2":
        return f"CONVERT(varchar(40), src.{n}, 127)"
    if b in ("datetime", "date"):
        return f"CONVERT(varchar(30), src.{n}, 126)"
    return f"src.{n}"


def _str_lit(v, unicode_):
    prefix, fn, limit = ("N", "NCHAR", 4000) if unicode_ else ("", "CHAR", 8000)
    parts, buf = [], []
    for ch in v:
        if ord(ch) < 32:
            if buf:
                parts.append(prefix + "'" + "".join(buf).replace("'", "''") + "'")
                buf = []
            parts.append(f"{fn}({ord(ch)})")
        else:
            buf.append(ch)
    if buf or not parts:
        parts.append(prefix + "'" + "".join(buf).replace("'", "''") + "'")
    if len(parts) > 1 and len(v) > limit:
        parts[0] = f"CAST({parts[0]} AS {'nvarchar' if unicode_ else 'varchar'}(max))"
    return "+".join(parts)


def literal(b, v):
    if v is None:
        return "NULL"
    if b in ("nvarchar", "nchar"):
        return _str_lit(v, True)
    if b in ("varchar", "char"):
        return _str_lit(v, False)
    if b in ("int", "bigint", "smallint", "tinyint"):
        return str(int(v))
    if b == "bit":
        return "1" if v else "0"
    if b in ("datetime2", "datetime", "date"):
        return "'" + v + "'"
    if b in ("decimal", "numeric"):
        return format(v, "f")
    if b == "float":
        return repr(float(v))
    if b == "varbinary":
        return "0x" + bytes(v).hex().upper()
    raise Stop(f"지원하지 않는 칸 형식: {b}")


def pk_columns(t):
    for ix in t["indexes"]:
        if ix["pk"]:
            return [(n, desc) for n, desc, _ in ix["keys"]]
    return None


def order_by(t):
    pk = pk_columns(t)
    if pk:
        return ", ".join(f"src.{qn(n)} {'DESC' if d else 'ASC'}" for n, d in pk)
    return ", ".join(f"src.{qn(c['name'])} ASC" for c in t["columns"] if not c["computed"])


class _Writer:
    def __init__(self, path, header, footer):
        self.path = path
        self.header = header
        self.footer = footer
        self.f = None
        self.rows = 0

    def write(self, line):
        if self.f is None:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            self.f = open(self.path, "wb")
            self.f.write((BOM + self.header).encode("utf-8"))
        self.f.write(line.encode("utf-8"))
        self.rows += 1

    def close(self):
        if self.f:
            self.f.write(self.footer.encode("utf-8"))
            self.f.close()


def export_table(conn, schema, t, cols, out_dir, bucket, hooks=None):
    """Write data files of one table. cols: exported column dicts in column_id order.
    Returns (rows_written, {relpath: sha256}). Files: data/<t>.sql or data/<t>/0X.sql."""
    full = qn(schema) + "." + qn(t["name"])
    names = ", ".join(qn(c["name"]) for c in cols)
    prefix = f"INSERT INTO {full} ({names}) VALUES ("
    ident = any(c["identity"] for c in cols)
    header = f"SET IDENTITY_INSERT {full} ON;\r\n" if ident else ""
    footer = f"SET IDENTITY_INSERT {full} OFF;\r\n" if ident else ""
    pk = pk_columns(t)
    pk_idx = [i for i, c in enumerate(cols) if pk and c["name"] in {n for n, _ in pk}]
    if pk:
        pk_pos = {c["name"]: i for i, c in enumerate(cols)}
        pk_idx = [pk_pos[n] for n, _ in pk if n in pk_pos]
    sql = (f"SELECT {', '.join(select_expr(c) for c in cols)} FROM {full} AS src ORDER BY {order_by(t)}")
    bases = [c["base_type"] for c in cols]
    writers = {}
    rel_single = f"data/{t['safe']}.sql"
    try:
        for row in conn.query_iter(sql):
            lits = [literal(b, v) for b, v in zip(bases, row)]
            line = prefix + ", ".join(lits) + ");\r\n"
            if bucket and pk_idx:
                key = "\t".join(lits[i] for i in pk_idx)
                rel = f"data/{t['safe']}/0{hashlib.sha256(key.encode('utf-8')).hexdigest()[0]}.sql"
            else:
                rel = rel_single
            w = writers.get(rel)
            if w is None:
                w = writers[rel] = _Writer(os.path.join(out_dir, rel.replace("/", os.sep)), header, footer)
            w.write(line)
    finally:
        for w in writers.values():
            w.close()
    total = sum(w.rows for w in writers.values())
    return total, {rel: sha256_file(w.path) for rel, w in writers.items()}


def checksum(conn, schema, table, col_names):
    """CHECKSUM_AGG(BINARY_CHECKSUM(...)) over the given column list (plan 6-3)."""
    if not col_names:
        return None
    cols = ", ".join(qn(n) for n in col_names)
    r = conn.query(f"SELECT COUNT_BIG(*), CHECKSUM_AGG(BINARY_CHECKSUM({cols})) FROM {qn(schema)}.{qn(table)}")
    return {"rows": int(r[0][0]), "checksum": r[0][1]}


def count_rows(conn, schema, table):
    return int(conn.scalar(f"SELECT COUNT_BIG(*) FROM {qn(schema)}.{qn(table)}"))
