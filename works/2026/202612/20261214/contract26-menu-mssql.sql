-- 도급계약관리26 화면 등록(HMP 데이터소스 · 멱등) — program 1 · service 1 · service_i18n 2(ko · en) · 생성 2026-12-11 · 정정 2026-12-15
-- 정정 2026-12-15: 화면 ID 를 DB 실제 등록값 so_constract26 · 부모 MENU_SO_SOB(계약관리) 로 맞춤. 옛 값(contract26 · so-menu)은 DB 에 없었음
--   · 서버 앵커 sob(SERVER)는 DB 에 이미 있음(부모 HIDDEN_ERP_SO) — 여기서 만들지 않음
--   · program_path 는 contract26-menu-path-fix-mssql.sql 반영 값(so/contract26)으로 바로 둠
-- service_id = 화면 서비스 ID · 서버 주소 첫 마디(/sob/…)의 권한은 sob 앵커가 판정 · 적용 뒤 권한 SQL(contract26-grant-mssql.sql) 적용
SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRAN;

IF NOT EXISTS (SELECT 1 FROM HMP.service WHERE system_id = N'ERP' AND service_id = N'MENU_SO_SOB')
 BEGIN ROLLBACK; THROW 53870, N'so_constract26 전: 부모 메뉴 MENU_SO_SOB 없음', 1; END;

INSERT INTO HMP.program (program_id, system_id, program_name, program_path, program_type, biz_group_id, handle_privacy_yn,
                         auth_max_level, auth_level1_term, auth_level2_term, use_yn, ins_user_id, ins_datetime)
SELECT N'so_constract26', N'ERP', N'도급계약관리26', N'so/contract26', N'SCREEN', NULL, N'N', 3, N'AUTH_TERM_VIEW', N'AUTH_TERM_INPUT', N'Y', N'contract26', SYSDATETIME()
 WHERE NOT EXISTS (SELECT 1 FROM HMP.program p WHERE p.program_id = N'so_constract26' AND p.system_id = N'ERP');

INSERT INTO HMP.service (service_id, system_id, service_name, service_type, parent_service_id, level, sort_order, is_menu, is_public, log_exclude_yn,
                         open_type, use_yn, tenant_id, program_id, ins_user_id, ins_system_id, ins_service_id, ins_datetime)
SELECT N'so_constract26', N'ERP', N'도급계약관리26', N'SCREEN', N'MENU_SO_SOB', 3, 80, N'Y', N'N', N'N', N'TAB', N'Y', N'DEFAULT', N'so_constract26', N'contract26', N'ERP', N'so_constract26', SYSDATETIME()
 WHERE NOT EXISTS (SELECT 1 FROM HMP.service s WHERE s.service_id = N'so_constract26' AND s.system_id = N'ERP');

INSERT INTO HMP.service_i18n (language, service_id, system_id, service_name, tenant_id, ins_user_id, ins_datetime)
SELECT v.lang, N'so_constract26', N'ERP', v.nm, N'DEFAULT', N'contract26', SYSDATETIME()
  FROM (VALUES (N'ko', N'도급계약관리26'), (N'en', N'도급계약관리26')) v(lang, nm)
 WHERE NOT EXISTS (SELECT 1 FROM HMP.service_i18n x WHERE x.language = v.lang AND x.service_id = N'so_constract26' AND x.system_id = N'ERP');

IF (SELECT COUNT(*) FROM HMP.program WHERE system_id = N'ERP' AND program_id = N'so_constract26') <> 1
 OR (SELECT COUNT(*) FROM HMP.service WHERE system_id = N'ERP' AND service_id = N'so_constract26') <> 1
 OR (SELECT COUNT(*) FROM HMP.service_i18n WHERE system_id = N'ERP' AND service_id = N'so_constract26') <> 2
 BEGIN ROLLBACK; THROW 53871, N'so_constract26 등록 후 program 1 · service 1 · i18n 2 가 맞지 않음', 1; END;
COMMIT;
