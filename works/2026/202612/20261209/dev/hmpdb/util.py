"""Shared helpers: stop exception, error classes, file writing, hashing."""
import datetime
import hashlib
import json
import os
import socket

# SQL Server error numbers treated as "permission denied" (plan 5-3)
PERM_ERRORS = {229, 230, 262, 297, 300, 15247, 2760, 3701, 15151, 1088, 4902, 2557}
SPACE_ERRORS = {9002, 1105}


class Stop(Exception):
    """Stop the command with a message and exit code (default 2)."""

    def __init__(self, msg, code=2, detail=None):
        super().__init__(msg)
        self.msg = msg
        self.code = code
        self.detail = detail or {}


class SqlError(Exception):
    """A SQL Server error raised while executing a statement."""

    def __init__(self, number, message, sql=None):
        super().__init__(f"{number}: {message}")
        self.number = number
        self.message = message
        self.sql = sql

    @property
    def is_permission(self):
        return self.number in PERM_ERRORS

    @property
    def is_space(self):
        return self.number in SPACE_ERRORS


def qn(name):
    """QUOTENAME equivalent."""
    return "[" + name.replace("]", "]]") + "]"


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


BOM = "﻿"


def sql_bytes(text):
    """.sql file bytes: UTF-8 with BOM; text must already use CRLF."""
    return (BOM + text).encode("utf-8")


def write_sql(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = sql_bytes(text)
    with open(path, "wb") as f:
        f.write(data)
    return sha256_bytes(data)


def read_sql(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return f.read()


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, sort_keys=True, default=str)
        f.write("\n")


def read_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_text(path, text):
    """.md files: UTF-8 with BOM and CRLF (plan 3-1)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    with open(path, "wb") as f:
        f.write(sql_bytes(text))


def now():
    return datetime.datetime.now()


def ts(dt=None):
    return (dt or now()).strftime("%Y%m%d-%H%M%S")


def iso(dt=None):
    return (dt or now()).strftime("%Y-%m-%d %H:%M:%S")


def pc_name():
    return socket.gethostname()


def fmt_mb(nbytes):
    if nbytes is None:
        return "?"
    return f"{nbytes / 1048576:,.1f}MB"


def safe_name(name):
    """File name for an object name (object names may hold characters invalid on Windows)."""
    bad = '<>:"/\\|?*'
    out = []
    for ch in name:
        if ch in bad or ord(ch) < 32:
            out.append("%%%02X" % ord(ch))
        else:
            out.append(ch)
    return "".join(out)
