"""Command line: hmpdb export | import | verify (plan 4). Value order: parameters -> settings JSON.
Test hooks are never passed from here (plan 8)."""
import argparse
import sys

from . import config


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    p = argparse.ArgumentParser(prog="hmpdb", description="MSSQL 스키마 export/import (결정적 SQL 스크립트)")
    sub = p.add_subparsers(dest="cmd", required=True)
    pe = sub.add_parser("export", help="스키마 전체를 스크립트로 export")
    pe.add_argument("--config", required=True)
    pe.add_argument("--path")
    pe.add_argument("--schema")
    for name, h in (("import", "export 결과로 대상 스키마를 전체 다시 만듦(트랜잭션 하나 · 실패하면 ROLLBACK)"),
                    ("verify", "import 결과 확인(V2)만 실행")):
        pi = sub.add_parser(name, help=h)
        pi.add_argument("--config", required=True)
        pi.add_argument("--path")
        pi.add_argument("--target-schema", dest="target_schema")
    a = p.parse_args(argv)
    try:
        cfg = config.load(a.config, a.cmd, a.path, getattr(a, "schema", None) or getattr(a, "target_schema", None))
    except config.Stop as e:
        print(f"[멈춤] {e.msg}")
        print("종료 코드: 2")
        return 2
    if a.cmd == "export":
        from . import exporter
        return exporter.run(cfg, hooks=None)["code"]
    if a.cmd == "import":
        from . import importer
        return importer.run(cfg, hooks=None)["code"]
    from . import verify
    return verify.run_command(cfg)["code"]


if __name__ == "__main__":
    sys.exit(main())
