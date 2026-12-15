-- 도급계약관리26(so_constract26) 호출 화면 사용목록 보정(HMP 데이터소스 · 멱등) — 생성 2026-12-15
-- 배경: 일반 역할은 HMP.service_api_usage 에 있는 주소만 통과한다(docs/dev-guide/process.md:133).
--   · 자동 추출(ScreenApiPaths)은 app.save(...) 와 파인더 custcode 의 /csz 주소를 못 잡는다 → MANUAL 로 넣는다
--   · 옛 이름(Constract26) MANUAL 2건은 현행 컨트롤러에 없는 주소라 지운다
-- 형식: db/data/sec-1335-caller-screen-20261212/01b-manual-api-usage-biz-mssql.sql 과 같음
-- 적용: DB 쓰기는 dp-ops 최신 worktree 에서만(CLAUDE.md 쓰기 단일화) — 이 파일은 적용 대상 SQL 만 보관
-- 적용 순서: 재시작(자동 추출 동기화) → 이 파일. 적용 뒤 SELECT 로 so_constract26 에 /sob/getGrd_Contract26 등 app.post 11종과 FilePanel 의 /attached-file/* 가 ANALYZED 로 생겼는지 확인한다
--   (안 생겼으면 그 경로도 MANUAL 로 추가 — so_contract 는 /attached-file/{confirm,delete,download,files,policy,resumable,resumable/*,upload,viewer-url} 9건 · 동기화 코드는 이 저장소에 없어 미확인)
-- 롤백: DELETE FROM HMP.service_api_usage WHERE system_id='ERP' AND service_id='so_constract26' AND source_type='MANUAL' AND ins_user_id='contract26';
--       (옛 2건 복구는 01b-manual-api-usage-biz-mssql.sql:421~422)
SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRAN;

INSERT INTO HMP.service_api_usage (system_id,service_id,api_path,api_service_id,source_type,use_yn,ins_user_id,ins_datetime)
SELECT N'ERP', N'so_constract26', v.p, v.s, N'MANUAL', N'Y', N'contract26', GETDATE()
  FROM (VALUES
        (N'/sob/setGrd_Contract26Joint',    N'sob'),
        (N'/sob/setGrd_Contract26Cust',     N'sob'),
        (N'/sob/setGrd_Contract26GntScrts', N'sob'),
        (N'/sob/setGrd_Contract26BndInfo',  N'sob'),
        (N'/csz/getGrd_CsCodeFind',         N'csz')
       ) v(p, s)
 WHERE NOT EXISTS (SELECT 1 FROM HMP.service_api_usage x
                    WHERE x.system_id = N'ERP' AND x.service_id = N'so_constract26' AND x.api_path = v.p);

DELETE FROM HMP.service_api_usage
 WHERE system_id = N'ERP' AND service_id = N'so_constract26' AND source_type = N'MANUAL'
   AND api_path IN (N'/sob/getGrd_Constract26', N'/sob/getGrd_Constract26Dtl');

IF (SELECT COUNT(*) FROM HMP.service_api_usage WHERE system_id = N'ERP' AND service_id = N'so_constract26'
       AND api_path IN (N'/sob/setGrd_Contract26Joint', N'/sob/setGrd_Contract26Cust', N'/sob/setGrd_Contract26GntScrts',
                        N'/sob/setGrd_Contract26BndInfo', N'/csz/getGrd_CsCodeFind')) <> 5
 BEGIN ROLLBACK; THROW 53881, N'so_constract26 사용목록 보정 뒤 5건이 맞지 않음', 1; END;
COMMIT;
