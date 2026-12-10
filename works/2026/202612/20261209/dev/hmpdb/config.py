"""Settings JSON: read, check required/unknown keys, resolve relative paths (plan 5-1).

Temporary composition: when a secret store is chosen, connection info supply can move here.
"""
import json
import os

from .util import Stop

ALLOWED = {
    "db": {"host", "port", "database", "schema", "user", "expectServer"},
    "secret": {"provider", "password", "ref"},
    "path": None,
    "rules": None,
    "reportPath": None,
    "import": {"allowWrite", "preExport", "keepRows", "dropTargetOnlyObjects"},
}
KEEPROW_KEYS = {"table", "where"}
PROVIDER_KEYS = {"json": "password", "env": "ref", "prompt": None}


class Config:
    def __init__(self, raw, config_path):
        self.raw = raw
        self.config_path = os.path.abspath(config_path)
        self.config_dir = os.path.dirname(self.config_path)
        db = raw.get("db", {})
        self.host = db.get("host")
        self.port = db.get("port")
        self.database = db.get("database")
        self.schema = db.get("schema")
        self.user = db.get("user")
        self.expect_server = db.get("expectServer")
        self.secret = raw.get("secret", {})
        self.path = self._resolve(raw.get("path"))
        self.rules = self._resolve(raw.get("rules"))
        self.report_path = self._resolve(raw.get("reportPath"))
        imp = raw.get("import", {})
        self.allow_write = imp.get("allowWrite") is True
        self.pre_export = self._resolve(imp.get("preExport"))
        self.keep_rows = imp.get("keepRows") or []
        self.drop_target_only = imp.get("dropTargetOnlyObjects") is True

    def _resolve(self, p):
        if not p:
            return None
        if os.path.isabs(p):
            return os.path.normpath(p)
        return os.path.normpath(os.path.join(self.config_dir, p))

    def db_dict(self):
        return {"host": self.host, "port": self.port, "database": self.database,
                "schema": self.schema, "user": self.user, "expectServer": self.expect_server}


def _check_unknown(raw):
    bad = []
    if not isinstance(raw, dict):
        raise Stop("설정 파일의 최상위가 JSON 객체가 아님")
    for k, v in raw.items():
        if k not in ALLOWED:
            bad.append(k)
            continue
        sub = ALLOWED[k]
        if sub is not None:
            if not isinstance(v, dict):
                raise Stop(f"설정 키 `{k}` 는 객체여야 함")
            for k2 in v:
                if k2 not in sub:
                    bad.append(f"{k}.{k2}")
    keep = raw.get("import", {}).get("keepRows")
    if keep is not None:
        if not isinstance(keep, list):
            raise Stop("설정 키 `import.keepRows` 는 목록이어야 함")
        for i, item in enumerate(keep):
            if not isinstance(item, dict):
                raise Stop(f"설정 키 `import.keepRows[{i}]` 는 객체여야 함")
            for k2 in item:
                if k2 not in KEEPROW_KEYS:
                    bad.append(f"import.keepRows[{i}].{k2}")
            for k2 in KEEPROW_KEYS:
                if not item.get(k2):
                    raise Stop(f"설정 키 빠짐: import.keepRows[{i}].{k2}")
    if bad:
        raise Stop("모르는 설정 키: " + ", ".join(bad) + " — 키 이름을 확인하세요(쓰기 전에 멈춤)")


def load(config_path, command, path_override=None, schema_override=None):
    """Read and check the settings file for `command` (export|import|verify)."""
    if not config_path:
        raise Stop("--config 가 없음")
    if not os.path.isfile(config_path):
        raise Stop(f"설정 파일 없음: {os.path.abspath(config_path)}")
    try:
        with open(config_path, "r", encoding="utf-8-sig") as f:
            raw = json.load(f)
    except json.JSONDecodeError as e:
        raise Stop(f"설정 파일 JSON 오류: {e}")
    _check_unknown(raw)
    cfg = Config(raw, config_path)
    if path_override:
        cfg.path = os.path.abspath(path_override)  # parameters are relative to the current folder
    if schema_override:
        cfg.schema = schema_override
    missing = []
    for k, v in (("db.host", cfg.host), ("db.port", cfg.port), ("db.database", cfg.database),
                 ("db.user", cfg.user), ("db.expectServer", cfg.expect_server)):
        if v in (None, ""):
            missing.append(k)
    if not cfg.schema:
        missing.append("db.schema (또는 " + ("--schema" if command == "export" else "--target-schema") + ")")
    prov = cfg.secret.get("provider")
    if not prov:
        missing.append("secret.provider")
    elif prov not in PROVIDER_KEYS:
        raise Stop(f"모르는 비밀 공급자: {prov} (json · env · prompt)")
    elif PROVIDER_KEYS[prov] and not cfg.secret.get(PROVIDER_KEYS[prov]):
        missing.append("secret." + PROVIDER_KEYS[prov])
    if not cfg.path:
        missing.append("path (또는 --path)")
    if command == "export" and not cfg.rules:
        missing.append("rules")
    if missing:
        raise Stop("설정 값 빠짐: " + ", ".join(missing))
    if not isinstance(cfg.port, int):
        raise Stop("db.port 는 숫자여야 함")
    return cfg
