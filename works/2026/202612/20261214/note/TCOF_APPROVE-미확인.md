# TCOF_APPROVE 미확인 사항 (contract26 결재정보 조회)

- 작성일: 2026-12-14
- 대상: erp-sob-contract26.xml 의 selectAprvInfo (AS-IS Contract.xml get_ContSoAprvInfo 변환분)
- 대상 DB: ERP 업무 DB(MCP erp, datasource MAIN), 스키마 VPLUS40

## 1. 개요

- Contract.xml 변환 중 결재정보 조회 구문(selectAprvInfo)이 VPLUS40.TCOF_APPROVE 의 APRV_NO_GW, APRV_STATS 칼럼을 읽도록 옮겨졌음
- 개발 중 사용한 MCP erp 조회 계정으로는 TCOF_APPROVE 를 직접 조회할 수 없어, 두 칼럼의 존재와 값 체계를 직접 확인하지 못함
- 이 문서는 확인한 것, 확인하지 못한 것, 확인 방법, 결정이 필요한 사항을 정리함

## 2. 확인한 것

- 테이블 존재: OBJECT_ID('VPLUS40.TCOF_APPROVE') 가 값(2102298549)을 돌려주고 U(사용자 테이블)로 판정됨
- APRV_NO, APRV_STATS 칼럼 사용: 같은 DB 의 프로시저 정의에서 확인함
  - PSOC_CONTRACT_Q: LEFT JOIN VPLUS40.TCOF_APPROVE Z ON A.APRV_NO = Z.APRV_NO, 정의 본문에 APRV_STATS 사용
  - PSOC_CONTRACT_S: LEFT JOIN VPLUS40.TCOF_APPROVE B ON A.APRV_NO = B.APRV_NO, B.APRV_STATS IN ('1010','1030','3010') 이면 수정·삭제 거절
  - 따라서 APRV_NO 와 APRV_STATS 는 운영 중인 SP 가 이미 읽는 칼럼임
- APRV_NO_GW 사용 사례: erp-bma-bgtAddList.xml 의 selectAprvInfo 가 Z.APRV_NO_GW 를 같은 조인으로 읽음(46줄, 119줄)
- TSOC_CONTRACT: 323행 중 APRV_NO 보유 145건

## 3. 확인하지 못한 것

| 항목 | 상태 | 사유 |
|---|---|---|
| TCOF_APPROVE 에 APRV_NO_GW 칼럼이 있는지 | 직접 미확인 | PSOC_CONTRACT_Q·S·W·GW_Q 정의 어디에도 APRV_NO_GW 가 없음. 간접 근거는 erp-bma-bgtAddList.xml 한 곳뿐임 |
| TCOF_APPROVE 의 행 수, 값 분포 | 미확인 | SELECT 거절 |
| APRV_STATS 의 실제 값 체계 | 부분 확인 | PSOC_CONTRACT_S 가 1010, 1030, 3010 을 쓰는 것만 확인. 전체 분포는 미확인 |
| selectAprvInfo 의 실행 성공 여부 | 미확인 | 서버 미기동 상태에서 SQL 실행 시험을 하지 않음 |

- 조회 거절 내용: MCP erp sql_query 가 SELECT TOP 0 과 INFORMATION_SCHEMA 조회에 "조회 권한이 없는 테이블" 로 응답함
- sys.objects, sys.schemas, sys.parameters 도 같은 사유로 조회할 수 없음. OBJECT_ID, OBJECT_DEFINITION 만 사용 가능

## 4. 영향

- APRV_NO_GW 칼럼이 없으면 selectAprvInfo 실행 시 칼럼 오류가 발생하며, 결재정보 조회 엔드포인트 /sob/getFrm_Contract26Aprv 가 실패함
- 이 엔드포인트는 현재 contract26.js 에서 호출하지 않으므로 화면 동작에는 영향 없음. 결재 연동 화면을 만들 때 영향이 생김
- 계약정보 조회(PSOC_CONTRACT_Q)와 저장(PSOC_CONTRACT_S)은 APRV_NO, APRV_STATS 만 쓰므로 영향 없음

## 5. 결재 원장 기준 불일치 (결정 필요)

- contract26: AS-IS 와 SP 기준으로 VPLUS40.TCOF_APPROVE 를 읽음
- 같은 모듈의 erp-sob-contract.xml, erp-sob-chgContract.xml: 결재 원장을 HMP.gw_approval 로 전환함
  - 대응: APRV_NO → doc_id, APRV_STATS → status
  - 상태는 CO91 코드(0000, 1010, 2010, 3010)로 변환해 반환함
- 같은 계약을 두 화면이 서로 다른 원장에서 읽으면 결재상태 값이 다르게 보일 수 있음
- 결정 사항
  - 안 1: contract26 도 SP 와 동일하게 TCOF_APPROVE 유지
  - 안 2: contract.xml 과 동일하게 HMP.gw_approval 기준으로 변경(상태 코드 변환 포함)

## 6. 확인 방법

- 조회 권한이 있는 계정으로 아래를 실행함
  - SELECT TOP 5 APRV_NO, APRV_NO_GW, APRV_STATS FROM VPLUS40.TCOF_APPROVE
  - SELECT APRV_STATS, COUNT(*) FROM VPLUS40.TCOF_APPROVE GROUP BY APRV_STATS
  - SELECT COL_LENGTH('VPLUS40.TCOF_APPROVE', 'APRV_NO_GW')
- 서버 재기동 후 로그인 상태에서 /sob/getFrm_Contract26Aprv 를 SIT_CD, DGR_CONT_SEQ 를 담아 호출해 오류 없이 한 행이 반환되는지 확인함
- 결과에 따라 칼럼이 없으면 selectAprvInfo 에서 APRV_NO_GW 를 제거하거나 원장 기준을 변경함

## 7. 조치사항

- 위 확인 쿼리 실행 및 결과 기록: 조회 권한이 있는 담당자 필요
- 원장 기준(안 1 또는 안 2) 결정: 사용자 결정 필요
- 결정 후 selectAprvInfo 수정 및 재검증 필요
