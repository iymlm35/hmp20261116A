"""Reports (.md with BOM/CRLF, .json without BOM) and exit codes (plan 6-3)."""
import os

from .util import SqlError, Stop, write_json, write_text

EXIT_OK, EXIT_WARN, EXIT_FAIL = 0, 1, 2


class Report:
    def __init__(self, kind, out=print):
        self.kind = kind
        self.out = out
        self.md = [f"# hmpdb {kind} 보고서", ""]
        self.data = {"kind": kind, "sections": {}}
        self.code = EXIT_OK

    def say(self, msg):
        """Show on screen and keep in the report."""
        self.out(msg)
        self.md.append(msg if msg.startswith(("|", "-", "#", " ")) else msg + "  ")

    def section(self, title):
        self.md += ["", f"## {title}", ""]

    def set(self, key, value):
        self.data[key] = value

    def kv(self, key, value, show=True):
        self.data["sections"][key] = value
        line = f"- **{key}**: {value}"
        self.md.append(line)
        if show:
            self.out(f"{key}: {value}")

    def table(self, headers, rows, key=None, limit=None):
        if key:
            self.data[key] = [dict(zip(headers, r)) for r in rows]
        if not rows:
            self.md.append("(없음)")
            return
        self.md.append("| " + " | ".join(headers) + " |")
        self.md.append("|" + "---|" * len(headers))
        shown = rows if limit is None else rows[:limit]
        for r in shown:
            self.md.append("| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in r) + " |")
        if limit is not None and len(rows) > limit:
            self.md.append(f"| … 외 {len(rows) - limit}건 (json 참조) |" + "|" * (len(headers) - 1))

    def warn(self):
        self.code = max(self.code, EXIT_WARN)

    def fail(self):
        self.code = EXIT_FAIL

    def error(self, exc, where=None):
        """Show an error; permission errors are marked (plan 5-3)."""
        self.fail()
        info = {"where": where}
        if isinstance(exc, SqlError):
            label = "권한 부족" if exc.is_permission else ("공간 부족" if exc.is_space else "SQL 오류")
            info.update({"kind": label, "number": exc.number, "message": exc.message,
                         "statement": (exc.sql or "")[:2000]})
            info.update(getattr(exc, "context", {}) or {})
            self.say(f"[{label}] 오류 {exc.number}: {exc.message}")
            if getattr(exc, "context", None):
                for k, v in exc.context.items():
                    self.say(f"  {k}: {v}")
            if exc.sql:
                self.say("  문장: " + exc.sql[:300].replace("\r\n", " ").replace("\n", " "))
        elif isinstance(exc, Stop):
            info.update({"kind": "멈춤", "message": exc.msg, "detail": exc.detail})
            self.say(f"[멈춤] {exc.msg}")
            for k, v in (exc.detail or {}).items():
                if k not in ("sql",):
                    self.say(f"  {k}: {v}")
        else:
            info.update({"kind": "예외", "message": f"{type(exc).__name__}: {exc}"})
            self.say(f"[예외] {type(exc).__name__}: {exc}")
        if where:
            self.say(f"  위치: {where}")
        self.data.setdefault("errors", []).append(info)
        return info

    def write(self, folder, name):
        self.data["exit_code"] = self.code
        self.md += ["", f"**종료 코드: {self.code}**", ""]
        md = os.path.join(folder, name + ".md")
        js = os.path.join(folder, name + ".json")
        write_text(md, "\n".join(self.md) + "\n")
        write_json(js, self.data)
        return md, js
