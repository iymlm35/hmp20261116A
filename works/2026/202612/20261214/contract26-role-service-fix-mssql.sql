-- contract26 역할-서비스 권한 보정(HMP 데이터소스 · 멱등) — 생성 2026-12-15
-- 대상: HMP.role_service 의 service_id = so_constract26(contract26 화면 등록 ID) 행
-- 기준: 같은 역할의 service_id = so_contract(contract.js) 행의 값
-- 증상 1: 첨부파일 탭 업로드 시 「UPLOAD_FAILED」 → allow_file_upload / allow_file_download 가 'N'
-- 증상 2: 공동도급사 탭 사업자번호(BRNO) 셀 돋보기·Enter 로 코드파인더가 안 열림 → privacy_level 이 'NONE'(so_contract 는 'EDIT')
-- 적용: DB 쓰기는 dp-ops 최신 worktree 에서만(CLAUDE.md 쓰기 단일화) — 이 파일은 적용 대상 SQL 만 보관
SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRAN;
UPDATE t
   SET t.allow_file_upload   = s.allow_file_upload,
       t.allow_file_download = s.allow_file_download,
       t.privacy_level       = s.privacy_level
  FROM HMP.role_service t
  JOIN HMP.role_service s
    ON s.system_id  = t.system_id
   AND s.role_id    = t.role_id
   AND s.service_id = N'so_contract'
 WHERE t.system_id  = N'ERP'
   AND t.service_id = N'so_constract26'
   AND (   ISNULL(t.allow_file_upload,   N'') <> ISNULL(s.allow_file_upload,   N'')
        OR ISNULL(t.allow_file_download, N'') <> ISNULL(s.allow_file_download, N'')
        OR ISNULL(t.privacy_level,       N'') <> ISNULL(s.privacy_level,       N''));
SELECT @@ROWCOUNT AS updated_rows;
COMMIT;
