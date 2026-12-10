"""T-SQL text helpers: protected ranges (literals/comments), read-only check,
module header normalization, CRLF outside literals, schema-name rename (plan 3-1, 5-3)."""
import re

from .util import Stop


def protected_ranges(text, dq_is_string=False):
    """Return list of (start, end, kind) for string literals and comments.
    kind: 'str' | 'comment' | 'bracket' | 'dq'. Bracket identifiers are reported so callers can
    treat them as identifiers; they are not 'protected' for rename."""
    out = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch == "'":
            j = i + 1
            while j < n:
                if text[j] == "'":
                    if j + 1 < n and text[j + 1] == "'":
                        j += 2
                        continue
                    break
                j += 1
            out.append((i, min(j + 1, n), "str"))
            i = j + 1
        elif ch == "-" and text.startswith("--", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append((i, j, "comment"))
            i = j
        elif ch == "/" and text.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if text.startswith("/*", j):
                    depth += 1
                    j += 2
                elif text.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            out.append((i, j, "comment"))
            i = j
        elif ch == "[":
            j = i + 1
            while j < n:
                if text[j] == "]":
                    if j + 1 < n and text[j + 1] == "]":
                        j += 2
                        continue
                    break
                j += 1
            out.append((i, min(j + 1, n), "bracket"))
            i = j + 1
        elif ch == '"':
            j = i + 1
            while j < n:
                if text[j] == '"':
                    if j + 1 < n and text[j + 1] == '"':
                        j += 2
                        continue
                    break
                j += 1
            out.append((i, min(j + 1, n), "str" if dq_is_string else "dq"))
            i = j + 1
        else:
            i += 1
    return out


def code_only(text):
    """Text with literals and comments replaced by spaces (positions kept)."""
    chars = list(text)
    for s, e, k in protected_ranges(text):
        if k in ("str", "comment"):
            for x in range(s, e):
                if chars[x] not in "\r\n":
                    chars[x] = " "
    return "".join(chars)


_WRITE_WORDS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|MERGE|DROP|ALTER|CREATE|EXEC|EXECUTE|GRANT|REVOKE|DENY|TRUNCATE|INTO|"
    r"BACKUP|RESTORE|DBCC|SET|DECLARE|BEGIN|COMMIT|ROLLBACK|SAVE|WAITFOR|SHUTDOWN|KILL|USE|OPENROWSET|OPENQUERY)\b",
    re.I)


def check_select_only(sql):
    """Raise Stop unless the statement is a single SELECT (or WITH ... SELECT)."""
    code = code_only(sql)
    # brackets are identifiers: blank them so names like [update_at] do not match
    chars = list(code)
    for s, e, k in protected_ranges(code):
        if k in ("bracket", "dq"):
            for x in range(s, e):
                chars[x] = " "
    body = "".join(chars).strip()
    first = re.match(r"(\w+)", body)
    if not first or first.group(1).upper() not in ("SELECT", "WITH"):
        raise Stop("읽기 전용 연결: SELECT 외 문장은 보내지 않음", detail={"sql": sql[:200]})
    if ";" in body.rstrip(";"):
        raise Stop("읽기 전용 연결: 여러 문장은 보내지 않음", detail={"sql": sql[:200]})
    m = _WRITE_WORDS.search(body)
    if m:
        raise Stop(f"읽기 전용 연결: SELECT 외 문장은 보내지 않음({m.group(1).upper()})", detail={"sql": sql[:200]})


def _first_code_pos(text):
    """Position of first char that is not whitespace or comment."""
    ranges = [r for r in protected_ranges(text) if r[2] == "comment"]
    i, n, ri = 0, len(text), 0
    while i < n:
        if text[i].isspace():
            i += 1
            continue
        hit = None
        for s, e, k in ranges:
            if s == i:
                hit = e
                break
        if hit is not None:
            i = hit
            continue
        return i
    return n


_CREATE = re.compile(r"CREATE(\s+OR\s+ALTER)?\s+", re.I)


def module_header(definition, replacement):
    """Replace the first CREATE [OR ALTER] + following whitespace after leading comments."""
    p = _first_code_pos(definition)
    m = _CREATE.match(definition, p)
    if not m:
        raise Stop("모듈 정의 머리말(CREATE)을 찾지 못함", detail={"definition": definition[:200]})
    return definition[:p] + replacement + definition[m.end():]


def crlf_outside_literals(text):
    """Newlines outside string literals become CRLF; inside literals unchanged."""
    out, last = [], 0
    for s, e, k in protected_ranges(text):
        if k != "str":
            continue
        out.append(_crlf(text[last:s]))
        out.append(text[s:e])
        last = e
    out.append(_crlf(text[last:]))
    return "".join(out)


def _crlf(seg):
    return seg.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\r\n")


def module_file_definition(definition):
    """Definition as written to a module file (plan 3-1)."""
    d = module_header(definition, "CREATE OR ALTER ")
    d = crlf_outside_literals(d)
    return d.rstrip(" \t\r\n")


def normalize_module(definition):
    """Normalization used for module hash and line count (plan 6-3)."""
    d = definition.replace("\r\n", "\n").replace("\r", "\n")
    d = module_header(d, "CREATE ")
    lines = [ln.rstrip(" \t") for ln in d.split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def rename_schema(text, src, dst, dq_is_string=False):
    """Replace schema identifiers src -> dst outside literals/comments (case-sensitive), only when
    the identifier is followed by '.' (schema qualifier). Then stop if any identifier naming src
    (case-insensitive, since the database collation is case-insensitive) remains."""
    if src == dst:
        return text
    protected = [(s, e) for s, e, k in protected_ranges(text, dq_is_string) if k in ("str", "comment")]

    def is_protected(pos):
        for s, e in protected:
            if s <= pos < e:
                return True
        return False

    pat = re.compile(r"(\[" + re.escape(src.replace("]", "]]")) + r"\]|\"" + re.escape(src) + r"\"|(?<![\w@#$\]\"])"
                     + re.escape(src) + r"(?![\w@#$]))(?=\s*\.)")
    out, last = [], 0
    for m in pat.finditer(text):
        if is_protected(m.start()):
            continue
        tok = m.group(1)
        if tok.startswith("["):
            rep = "[" + dst.replace("]", "]]") + "]"
        elif tok.startswith('"'):
            rep = '"' + dst + '"'
        else:
            rep = dst if re.fullmatch(r"[A-Za-z_][\w@#$]*", dst) else "[" + dst.replace("]", "]]") + "]"
        out.append(text[last:m.start()])
        out.append(rep)
        last = m.end()
    out.append(text[last:])
    result = "".join(out)
    leftover = re.compile(r"(\[" + re.escape(src.replace("]", "]]")) + r"\]|\"" + re.escape(src) + r"\"|(?<![\w@#$\]\"])"
                          + re.escape(src) + r"(?![\w@#$]))(?=\s*\.)", re.I)
    prot2 = [(s, e) for s, e, k in protected_ranges(result, dq_is_string) if k in ("str", "comment")]
    for m in leftover.finditer(result):
        if not any(s <= m.start() < e for s, e in prot2):
            raise Stop(f"스키마 이름 바꾸기 뒤에도 원본 스키마 이름 `{m.group(1)}` 를 가리키는 식별자가 남음",
                       detail={"near": result[max(0, m.start() - 60):m.end() + 60]})
    return result


def split_go(text):
    """Split file text into batches on standalone GO lines written by the tool (plan 6-1)."""
    batches, cur = [], []
    for line in text.split("\r\n"):
        if line == "GO":
            batches.append("\r\n".join(cur))
            cur = []
        else:
            cur.append(line)
    tail = "\r\n".join(cur)
    if tail.strip():
        batches.append(tail)
    return [b for b in batches if b.strip()]
