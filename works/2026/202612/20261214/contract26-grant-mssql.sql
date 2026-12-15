-- 도급계약관리26 화면 권한(HMP 데이터소스 · 멱등) — 권한 없는 화면은 메뉴에 안 보임 · 생성 2026-12-11 · 정정 2026-12-15
-- 정정 2026-12-15: service_id 를 DB 실제 등록값 so_constract26 으로 맞춤(옛 값 contract26 은 DB 에 없었음)
-- auth_level: 1 조회 · 2 저장(화면 Button authLevel · 서버 @Auth(authLevel) 와 같은 축 · 「>= 이면 허용」)
-- SYS_ADMIN · DEVELOPER 두 역할에 저장 단계(2)로 붙임 — 이미 있는 행(SYS_ADMIN 은 3)은 건드리지 않음 · 업무 역할은 화면 확정 뒤 추가(erp docs/dev-guide/server.md 8절)
SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRAN;
INSERT INTO HMP.role_service (role_id, service_id, system_id, auth_level, data_scope, scope_structure_type, allow_excel_export, allow_excel_import,
                              allow_file_download, allow_file_upload, allow_print, privacy_level, use_yn, tenant_id, ins_user_id, ins_datetime)
SELECT v.rid, N'so_constract26', N'ERP', v.lv, N'ALL', NULL, N'Y', N'N', N'Y', N'Y', N'Y', N'EDIT', N'Y', N'DEFAULT', N'contract26', SYSDATETIME()
  FROM (VALUES (N'SYS_ADMIN', 2), (N'DEVELOPER', 2)) v(rid, lv)
 WHERE NOT EXISTS (SELECT 1 FROM HMP.role_service x WHERE x.system_id = N'ERP' AND x.role_id = v.rid AND x.service_id = N'so_constract26');
COMMIT;
