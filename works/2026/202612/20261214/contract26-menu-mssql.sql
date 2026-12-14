-- contract26 화면 등록(HMP 데이터소스 · 멱등) — program 1 · service 1 · service_i18n 2(ko · en) · 생성 2026-12-11
-- 바꿀 것: 부모 메뉴(so-menu · 실제 부모는 MENU_<모듈>_<하위> 꼴) · 업무그룹 · 정렬 · 이름(erp docs/dev-guide/server.md 7절)
-- service_id = Controller @RequestMapping 첫 마디(TB-J21 · 없으면 403) · 적용 뒤 권한 SQL(contract26-grant-mssql.sql) 적용
SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRAN;

IF NOT EXISTS (SELECT 1 FROM HMP.service WHERE system_id = N'ERP' AND service_id = N'so-menu')
 BEGIN ROLLBACK; THROW 53870, N'contract26 전: 부모 메뉴 so-menu 없음', 1; END;

INSERT INTO HMP.program (program_id, system_id, program_name, program_path, program_type, biz_group_id, handle_privacy_yn,
                         auth_max_level, auth_level1_term, auth_level2_term, use_yn, ins_user_id, ins_datetime)
SELECT N'contract26', N'ERP', N'contract26', N'so/contract26', N'SCREEN', N'SO', N'N', 2, N'AUTH_TERM_VIEW', N'AUTH_TERM_INPUT', N'Y', N'contract26', SYSDATETIME()
 WHERE NOT EXISTS (SELECT 1 FROM HMP.program p WHERE p.program_id = N'contract26' AND p.system_id = N'ERP');

INSERT INTO HMP.service (service_id, system_id, service_name, service_type, parent_service_id, level, sort_order, is_menu, is_public, log_exclude_yn,
                         open_type, use_yn, tenant_id, program_id, ins_user_id, ins_system_id, ins_service_id, ins_datetime)
SELECT N'contract26', N'ERP', N'contract26', N'SCREEN', N'so-menu', 3, 10, N'Y', N'N', N'N', NULL, N'Y', N'DEFAULT', N'contract26', N'contract26', N'ERP', N'contract26', SYSDATETIME()
 WHERE NOT EXISTS (SELECT 1 FROM HMP.service s WHERE s.service_id = N'contract26' AND s.system_id = N'ERP');

-- 서버 주소 첫 마디(/sob/…)가 화면 서비스 ID 와 다름 — 권한 판정용 SERVER 앵커(메뉴 아님 · 부모 = 화면)
INSERT INTO HMP.service (service_id, system_id, service_name, service_type, parent_service_id, level, sort_order, is_menu, is_public, log_exclude_yn,
                         open_type, use_yn, tenant_id, program_id, ins_user_id, ins_system_id, ins_service_id, ins_datetime)
SELECT N'sob', N'ERP', N'contract26', N'SERVER', N'contract26', 4, 10, N'N', N'N', N'N', NULL, N'Y', N'DEFAULT', N'contract26', N'contract26', N'ERP', N'contract26', SYSDATETIME()
 WHERE NOT EXISTS (SELECT 1 FROM HMP.service s WHERE s.service_id = N'sob' AND s.system_id = N'ERP');

INSERT INTO HMP.service_i18n (language, service_id, system_id, service_name, tenant_id, ins_user_id, ins_datetime)
SELECT v.lang, N'contract26', N'ERP', v.nm, N'DEFAULT', N'contract26', SYSDATETIME()
  FROM (VALUES (N'ko', N'contract26'), (N'en', N'Contract26')) v(lang, nm)
 WHERE NOT EXISTS (SELECT 1 FROM HMP.service_i18n x WHERE x.language = v.lang AND x.service_id = N'contract26' AND x.system_id = N'ERP');

IF (SELECT COUNT(*) FROM HMP.program WHERE system_id = N'ERP' AND program_id = N'contract26') <> 1
 OR (SELECT COUNT(*) FROM HMP.service WHERE system_id = N'ERP' AND service_id = N'contract26') <> 1
 OR (SELECT COUNT(*) FROM HMP.service_i18n WHERE system_id = N'ERP' AND service_id = N'contract26') <> 2
 BEGIN ROLLBACK; THROW 53871, N'contract26 등록 후 program 1 · service 1 · i18n 2 가 맞지 않음', 1; END;
COMMIT;
