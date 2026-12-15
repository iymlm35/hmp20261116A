# 도급계약관리 contract26.js API 호출 요약

## 1. 개요

- 대상 파일: products-erp/app/src/main/resources/pages/so/contract26.js
- 호출 방식: 전부 POST, 경로 첫 마디 /sob
- 엔드포인트 17개, 호출 지점 20곳 (app.post · app.save 기준 실측)
- 조회(get) 9개, 저장·처리(set) 8개
- 서버 호출이 없는 동작: 변경계약관리 버튼(btnChgContract)은 app.open('so_chgContract') 로 메뉴 탭만 연다
- keyBody(): 선택된 마스터 행의 SIT_CD, DGR_CONT_SEQ 를 만든다. 선택 행이 없거나 신규 모드이면 null 이며 이때 호출하지 않는다

## 2. 조회(get)

| # | 엔드포인트 | 호출 위치(줄) | 요청 본문 | 결과 반영 | 용도 |
|---|---|---|---|---|---|
| 1 | /sob/getGrd_Contract26 | loadMaster(465) | 'search' (검색조건 객체) | masterStore | 계약 마스터 목록 조회. 조회와 저장 뒤 재조회 공용 |
| 2 | /sob/getGrd_Contract26Dtl | loadDetail(477) | SIT_CD, DGR_CONT_SEQ | detailStore | 선택 계약의 디테일 목록 |
| 3 | /sob/getGrd_Contract26SiteSel | getSite(613) | SRCH_CORP_CD, SRCH_STE_NM | siteStore (직접 setData) | 신규 계약 현장 선택 팝업 목록. 1건이면 자동 선택 |
| 4 | /sob/getGrd_Contract26ChgCont | getChg(736) | keyBody() | chgStore (pivotChg 로 3줄 변환) | 변경계약내역 탭. 서버 1줄을 변경전·변경후·증감 3줄로 변환 |
| 5 | /sob/getGrd_Contract26Joint | getJoint(766) | keyBody() | jointStore | 공동도급사 탭 |
| 6 | /sob/getGrd_Contract26Cust | getCust(771) | keyBody() | custStore | 거래처 탭 |
| 7 | /sob/getGrd_Contract26GntScrts | getGnt(776) | keyBody() | gntStore | 보증증권 탭 |
| 8 | /sob/getGrd_Contract26BndInfo | getBnd(781) | keyBody() | bndStore | 보증보험 탭 |
| 9 | /sob/getFrm_Contract26Atfl | getAtfl(837) | keyBody() | attach.uploadId, attach.orig | 첨부 탭. 계약 행의 첨부 그룹(ATFL_GRP) 조회 |

## 3. 저장·처리(set)

| # | 엔드포인트 | 호출 위치(줄) | 요청 본문 | 방식 | 용도 |
|---|---|---|---|---|---|
| 10 | /sob/setFrm_Contract26 | saveNew(646) | currDetails + WRK_TP 'I' | app.post | 신규 계약 저장. 실패 시 팝업을 닫지 않음 |
| 10 | /sob/setFrm_Contract26 | 수정 저장(681) | currDetails + WRK_TP 'U' | app.post (UPDATE_SUCCESS) | 폼 변경분 수정 저장 |
| 10 | /sob/setFrm_Contract26 | deleteContract(901) | WRK_TP 'D', SIT_CD, DGR_CONT_SEQ | app.post (DELETE_COMPLETE) | 계약 삭제. 서버는 키 2개만 사용 |
| 11 | /sob/setGrd_Contract26Dtl | 678, 684 | detailStore 변경분 | app.save | 디테일 그리드 저장. 변경이 없으면 안내만 표시 |
| 12 | /sob/setGrd_Contract26Joint | 811 | inserted, updated, deleted | app.post | 공동도급사 저장. 필수값 검증, UNTK_AMT 계산 뒤 재조회 |
| 13 | /sob/setGrd_Contract26Cust | onSaveCust(445) | custStore 변경분 | app.save (저장 뒤 getCust) | 거래처 저장 |
| 14 | /sob/setGrd_Contract26GntScrts | onSaveGnt(446) | gntStore 변경분 | app.save (저장 뒤 getGnt) | 보증증권 저장 |
| 15 | /sob/setGrd_Contract26BndInfo | onSaveBnd(447) | bndStore 변경분 | app.save (저장 뒤 getBnd) | 보증보험 저장 |
| 16 | /sob/setFrm_Contract26Atfl | saveAtfl(851) | SIT_CD, DGR_CONT_SEQ, ATFL_GRP | app.post | 첨부 그룹 저장. 값 변경이 없으면 호출하지 않고 안내만 표시 |
| 17 | /sob/setFrm_Contract26Prg | setProgress(863) | WRK_TP, SIT_CD, DGR_CONT_SEQ, CONT_DT, CONT_DIV, SCNT_YN | app.post | 계약 진행 처리. 호출 뒤 reloadMaster 로 재조회 |

## 4. setFrm_Contract26Prg 의 WRK_TP 별 처리

| WRK_TP | 버튼 | 의미 | 비고 |
|---|---|---|---|
| DGR_CONT | btnContDgr | 차수공사계약증가 | 처리 뒤 새 차수 행(현장+차수+1+000)을 다시 선택 |
| CONT_CMPL | btnContCmpl | 계약완료 | 재조회 키는 선택 행 KEY |
| CONT_CNC | btnContCnc | 완료취소 | 재조회 키는 선택 행 KEY |
| CONT_END | btnContE | 계약종료 | 재조회 키는 선택 행 KEY |

- 법인 코드는 서버가 DB 값으로 채운다
- 본문 값은 저장된 선택 행에서 가져오며, 폼의 저장 전 편집값은 보내지 않는다
- 각 버튼은 호출 전에 확인창(app.confirm)을 거친다
