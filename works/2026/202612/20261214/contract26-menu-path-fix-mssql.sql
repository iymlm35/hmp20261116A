-- 도급계약관리26 메뉴 PATH 정정(HMP 데이터소스 · 멱등) — 화면 파일 constract26 → contract26 개명 반영 · 2026-12-14
-- 대상: HMP.program so_constract26(ERP) program_path so/constract26 → so/contract26 (pages/so/contract26.js)
-- 메뉴코드(service_id · program_id so_constract26)는 그대로 둠 — 권한 26건 · 다국어 2건이 이 ID 를 참조
SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRAN;

UPDATE HMP.program
   SET program_path = N'so/contract26', upd_user_id = N'contract26', upd_datetime = SYSDATETIME()
 WHERE system_id = N'ERP' AND program_id = N'so_constract26' AND program_path = N'so/constract26';

IF (SELECT COUNT(*) FROM HMP.program WHERE system_id = N'ERP' AND program_id = N'so_constract26' AND program_path = N'so/contract26') <> 1
 OR EXISTS (SELECT 1 FROM HMP.program WHERE system_id = N'ERP' AND program_path LIKE N'%constract%')
 BEGIN ROLLBACK; THROW 53880, N'so_constract26 PATH 정정 후 so/contract26 1건이 아니거나 constract 경로가 남음', 1; END;
COMMIT;
