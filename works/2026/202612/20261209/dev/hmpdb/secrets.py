"""Secret providers (plan 5-1). Now: json, env, prompt. Later: a secret store provider."""
import getpass
import os

from .util import Stop


def get_password(cfg):
    prov = cfg.secret.get("provider")
    if prov == "json":
        return cfg.secret["password"]
    if prov == "env":
        ref = cfg.secret["ref"]
        pw = os.environ.get(ref)
        if not pw:
            raise Stop(f"비밀번호 없음: 환경변수 {ref} 가 비어 있음")
        return pw
    if prov == "prompt":
        try:
            pw = getpass.getpass(f"{cfg.user}@{cfg.host}:{cfg.port} 비밀번호: ")
        except (EOFError, KeyboardInterrupt):
            pw = ""
        if not pw:
            raise Stop("비밀번호 없음: 입력되지 않음")
        return pw
    raise Stop(f"모르는 비밀 공급자: {prov}")
