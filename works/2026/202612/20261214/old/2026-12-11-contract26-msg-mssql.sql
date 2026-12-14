-- contract26 메시지(HMP 데이터소스 · 멱등) — 화면 app.msg('<키>') · 서버 BizError("<키>") · ko · en 두 언어 · 생성 2026-12-11
-- 위치: app/src/main/resources/db/module/erp/upgrade/<날짜>-contract26-msg-mssql.sql(erp docs/dev-guide/server.md 10절)
SET NOCOUNT ON;

INSERT INTO HMP.message (message_id, language, message_text, system_id, tenant_id, ins_user_id, ins_datetime)
SELECT v.id, v.lang, v.txt, 'ERP', 'DEFAULT', 'module:erp', GETDATE()
  FROM (VALUES ('CONTRACT26_NO_SEL', 'ko', N'선택한 행이 없습니다.'),
               ('CONTRACT26_NO_SEL', 'en', N'No row is selected.'),
               ('WRN001', 'ko', N'저장되지 않은 데이터가 있습니다. 계속 진행하시겠습니까?'),
               ('WRN001', 'en', N'There is unsaved data. Do you want to continue?'),
               ('ALR001', 'ko', N'저장할 내역이 없습니다.'),
               ('ALR001', 'en', N'There is nothing to save.'),
               ('CS_REQUIRED_ITEM', 'ko', N'{0}은(는) 필수항목입니다.'),
               ('CS_REQUIRED_ITEM', 'en', N'{0} is required.')) v(id, lang, txt)
 WHERE NOT EXISTS (SELECT 1 FROM HMP.message m WHERE m.system_id = 'ERP' AND m.tenant_id = 'DEFAULT' AND m.message_id = v.id AND m.language = v.lang);
