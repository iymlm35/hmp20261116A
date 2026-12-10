"""Test hooks (plan 9-1 「시험 옵션」). Only test code builds a Hooks object and passes it to
exporter.run / importer.run; cli.py always passes None. An import given hooks never COMMITs."""


class Hooks:
    def __init__(self, skip_file_hash=False, error_after=None, export_query=None, before_v2=None, kill_at=None):
        self.skip_file_hash = skip_file_hash  # (1) import 2: skip file hash check
        self.error_after = error_after        # (2) (stage, file) -> SQL Server error number or None
        self.export_query = export_query      # (3) export stage -> SELECT to run
        self.before_v2 = before_v2            # (4) conn -> None, runs between 8 and 9
        self.kill_at = kill_at                # (5) (stage, batch_no) -> True to os._exit

    def describe(self):
        names = []
        if self.skip_file_hash:
            names.append("① 파일 해시 검사 끄기")
        if self.error_after:
            names.append("② 오류로 바꿔 돌려주기")
        if self.export_query:
            names.append("③ 조회 끼워 넣기")
        if self.before_v2:
            names.append("④ V2 직전 문장 실행")
        if self.kill_at:
            names.append("⑤ 강제 종료")
        return ", ".join(names) or "(옵션 없음)"
