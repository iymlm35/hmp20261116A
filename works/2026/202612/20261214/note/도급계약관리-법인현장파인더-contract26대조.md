# 도급계약관리 법인·현장 파인더 — AS-IS 분석 대비 contract26.js 구현 현황

## 개요

- 목적: `도급계약관리-법인현장파인더-영향분석.md`(AS-IS contract.jsp 분석)의 항목이 `contract26.js`에 구현됐는지, 다르게 구현됐는지, 미구현인지 판정함
- 대상: products-erp\app\src\main\resources\pages\so\contract26.js (1148줄), 서버 Contract26Service.java
- 비교 기준: AS-IS 분석 문서의 항목 24개. 같은 AS-IS를 변환한 TO-BE 화면 contract.js(도급계약관리)는 참고용으로만 인용함
- 판정 구분: 구현(AS-IS 동작과 같은 결과) / 다르게 구현(같은 목적이나 방식·범위가 다름) / 미구현(코드에 없음) / 해당 없음 / 확인 필요(코드만으로 판단 불가)
- 코드 수정 없음. 읽기 전용 대조 결과임

## 1. 판정 요약

| 구분 | 건수 | 항목 번호 |
|---|---|---|
| 구현 | 8 | 1, 2, 3, 7, 12, 18, 20, 24 |
| 다르게 구현 | 6 | 6, 10, 11, 15, 17, 19 |
| 미구현 | 8 | 4, 5, 8, 13, 14, 21, 22, 23 |
| 해당 없음 | 1 | 16 |
| 확인 필요 | 1 | 9 |
| 합계 | 24 | |

- 핵심 차이: 법인·현장 조건이 바뀔 때 화면을 비우고 현장을 지우는 동작(항목 13, 14)과 현장 파인더의 법인 종속(항목 4, 5)이 contract26.js에 없음
- 원인 근거: SearchBar에 `clearOnChange`, `clearTarget`, `@field-change`가 없고 Field(soSit)에 `params`가 없음 (contract26.js:765~767)

## 2. 항목별 판정

### 2-1. 조회조건

| 번호 | AS-IS 항목 | contract26.js 현황 | 판정 |
|---|---|---|---|
| 1 | 법인 파인더, 필수 | `<Field name="CORP_CD" nameField="CORP_NM" finder="corp" required>` (766줄) | 구현 |
| 2 | 법인 마지막 선택 기억 (cdfCkCd 쿠키) | 같은 Field의 `remember` 속성 (766줄) | 구현 |
| 3 | 현장 파인더 (module SO, SO_SIT) | `<Field name="SCH_SIT_CD" nameField="SCH_SIT_NM" finder="soSit">` (767줄). soSit은 SO_SIT 이식 파인더(erp-common-codeFind.xml selectSoSit) | 구현 |
| 4 | 현장 파인더에 법인코드 전달 (subParm &CORP_CD) | Field에 `:params` 없음. 서버는 params의 CORP_CD를 받으면 그 법인으로, 비면 로그인 법인으로 거름(ErpCodeFindService 447줄). contract.js는 `:params="{ CORP_CD: searchCorpCd }"`를 전달함 | 미구현 |
| 5 | 현장 파인더 열기 전 법인 선행 검사 (beforeOpen, "법인코드를 먼저 선택해주세요") | 템플릿에 검사 없음. 법인이 required라 조회 단계에서 걸릴 뿐 파인더 열기는 막지 않음. 플랫폼 finder 내부의 기본 동작 여부는 spec(Field)에 속성이 없어 확인되지 않음 | 미구현 |
| 6 | 현장 값 매핑 SIT_CD→SCH_SIT_CD, SIT_NM→SCH_SIT_NM | fn 배열 대신 Field `name`/`nameField` 자동 바인딩. 모델 키명(SCH_SIT_CD/NM)은 AS-IS와 같음 | 다르게 구현 |
| 7 | CHK_FINAL(0), CHK_ALL(1) hidden 체크 | search 모델에 기본값 '0', '1'만 둠 (48~49줄), 화면 필드 없음 | 구현 |
| 8 | 진입 파라미터 CORP_CD/NM, SIT_CD/NM을 조회조건에 세팅 (645~656줄) | `onLoad`, `onInit` 없음, `app.getParams` 미사용. contract.js는 onLoad에서 파라미터와 사용자 회사코드로 법인을 채우고 법인이 있으면 자동 조회함 | 미구현 |
| 9 | 조회조건 모델 키 | search 모델에 CORP_CD, CONT_NM, CONT_DIV, CHK_FINAL, CHK_ALL만 선언 (44~50줄). 화면 Field인 SCH_SIT_CD, SCH_SIT_NM, CORP_NM은 선언 없음. 서버는 SCH_SIT_CD를 읽음 (Contract26Service.list 62줄). 선언 없는 키가 조회 요청 본문에 실리는지 실화면에서 확인하지 못함. CONT_NM, CONT_DIV는 템플릿에 입력 칸이 없음 | 확인 필요 |

### 2-2. 이벤트

| 번호 | AS-IS 항목 | contract26.js 현황 | 판정 |
|---|---|---|---|
| 10 | 조건 변경 시점에 미저장 확인 (frmRibbon change, WRN003) | SearchBar `guard guardMessage="WRN001"`(765줄)이 조회 시점에 확인하고, 플랫폼은 조건 변경 시점에도 `guard` 판정(`hasPendingChanges` = 폼 변경)으로 확인함. 조건 변경 확인창 문구는 `guardMessage`가 아니라 화면 국소 문구 `unsavedConfirm`을 쓰는데 현재 선언이 없어 플랫폼 기본 문구임(WRN001 적용 확정, 구현계획 WP1) | 다르게 구현 |
| 11 | 미저장 검사 대상 frmDtl, ibSheet3~6, dext5Upload1·2 | `hasPendingChanges`가 `hasChange`를 호출하고 `hasChange`는 폼 변경(`ui.dirty`)만 봄 (442~448줄). 탭 그리드·첨부 변경은 탭 이동(`activeTab` watch의 `tabDirty`)에서만 검사. 폼 한정 변경감지는 사용자 요구사항임 | 다르게 구현 |
| 12 | 확인창 취소 시 조회조건 옛 값 복원 (gfnGetSearchOldVal) | 플랫폼 SearchBar가 `guard` 선언 시 아니오에서 바꾼 조건을 이전 값으로 되돌림(components-vue.js 모델 watch, `app.silentSet`). 코드는 불필요. 조회 시점 WRN001 취소는 조회만 막음 | 구현 |
| 13 | 법인 변경 시 현장 조회조건(SCH_SIT_CD/NM) 비움 | `@field-change` 핸들러 없음. 법인을 바꿔도 현장 값이 남음. contract.js는 `onSearchFieldChange`에서 비움 (contract.js:435~443) | 미구현 |
| 14 | 조건 변경 시 목록, 상세 폼, 탭 그리드 5개, 첨부 초기화 | `clearOnChange`, `clearTarget` 없음. 다음 [조회]까지 이전 법인 결과와 선택 행이 그대로 유지됨. 행 선택 변경 시에만 `masterSel` watch가 폼·탭을 다시 채움 (326~331줄) | 미구현 |
| 15 | 조건 변경 시 상단·탭 버튼 비활성 | 버튼은 선택 행 기반 파생 상태(`!hasRow()`, `!canEditRow()`, `!canCnc()`). 조건 변경 시점에 즉시 꺼지지 않고, 이전 결과 행이 남으면 버튼도 활성 상태로 유지됨 | 다르게 구현 |
| 16 | CHK_FINAL/CHK_ALL 변경 시 자동 조회 | 화면에 변경 수단(필드)이 없음 | 해당 없음 |

### 2-3. 통신

| 번호 | AS-IS 항목 | contract26.js 현황 | 판정 |
|---|---|---|---|
| 17 | 조회 POST /sob/getGrd_ContractInfo → PSOC_CONTRACT_Q | POST /sob/getGrd_Contract26 (`loadMaster`, 394~397줄) → 서버가 SCH_SIT_CD를 SIT_CD로 바꿔 PSOC_CONTRACT_Q 호출 (Contract26Service.list). 인자 10개, 끝에 CHG_FIX_ONLY(설정값) 추가 | 다르게 구현 |
| 18 | 법인 필수 검증 통과 시에만 통신 (vChk.frmRequired) | Field `required` + SearchBar `autoValidate` 기본값 true. 미입력 시 차단되는지 실화면 확인은 하지 않음 | 구현 |
| 19 | 조회 전 화면 전체 초기화 (ibSheet1.removeAll, fnResetAllDtl) | `loadMaster`는 `detailStore.clear()`만 수행. 목록은 응답으로 교체되고 이후 `masterSel` watch가 폼·탭을 다시 채움 | 다르게 구현 |
| 20 | 조회 후 첫 행 포커스 (onSearchFinish) | GridPanel `selectFirst keepSelection="KEY"` (771줄). 보던 행 복원은 AS-IS에 없는 추가 동작 | 구현 |
| 21 | 조회 후 [추가], [저장] 활성 (addTab1, saveTab1) | [저장]은 TitleBar 저장으로 존재. 신규 계약 [추가] 흐름은 없음 (`onChkDtl` 미정의 상태, 이번 변경 이전부터) | 미구현 |
| 22 | 현장선택 다이얼로그 POST /sob/getGrd_ContractSiteSel → PSOC_DEPT_Q, 확인 시 frmDtl에 현장 세팅 후 신규 저장(I) | 서버는 `getGrd_Contract26SiteSel` 엔드포인트와 `listSiteSel`을 갖췄으나 JS에서 호출하지 않음 | 미구현 |
| 23 | 신규 추가 시 frmDtl.CORP_CD = 조회조건 법인 (addTab1) | 신규 추가 흐름이 없어 해당 세팅도 없음 (항목 21과 같은 원인) | 미구현 |
| 24 | [변경계약관리] 클릭 시 CORP_CD, CORP_NM, SIT_CD, SIT_NM을 넘겨 메뉴 열기 | `app.open('so_chgContract', { pp: { CORP_CD, CORP_NM, SIT_CD, SIT_NM } })` (734~738줄). 법인명은 gfnGetDeptText 대신 `search.CORP_NM` 사용 | 구현 |

## 3. 영향 정리

- 법인 변경 후 [조회] 전 상태: 이전 법인의 목록·선택 행·폼·탭이 남고 현장 조건도 이전 값이 남음. 이 상태에서 [삭제], [계약완료] 등이 이전 행에 대해 활성임. 서버는 사용자 법인 권한(`requireCorpScope`)으로만 막고 조회조건 법인과의 일치는 보지 않음
- 현장 파인더 후보 범위: params를 넘기지 않아 CORP_CD가 비므로 로그인 법인 기준임. 조회조건 법인과 로그인 법인이 다르면 선택 가능한 현장과 조회조건 법인이 어긋날 수 있음
- 변경계약관리 등 다른 화면에서 이 화면을 열어 법인·현장을 넘기는 진입은 받지 못함. 반대 방향(이 화면에서 변경계약관리로 넘기기)은 구현됨

## 4. 조치 후보

우선순위는 영향 크기 기준임. 구현 지시가 있기 전에는 코드를 고치지 않음.

| 순위 | 대상 항목 | 조치 후보 | 참고 |
|---|---|---|---|
| 1 | 12~14, 15 | SearchBar에 `clearOnChange`, `clearTarget`(masterStore, detailStore 및 탭 스토어), `@field-change` 추가. 핸들러에서 폼·탭 초기화, 법인 변경 시 SCH_SIT_CD/NM 비움 | contract.js:984, 435~443. SearchBar spec에 해당 속성·이벤트 있음 |
| 2 | 4, 5 | soSit Field에 `:params="{ CORP_CD: ... }"` 전달. 법인 선행 검사는 platform finder 지원 여부 확인 후 결정 | contract.js:988. 서버는 params의 CORP_CD를 이미 사용함(확인 완료) |
| 3 | 8 | `onLoad`에서 `app.getParams()`로 CORP_CD/NM, SIT_CD/NM 세팅, 법인이 있으면 자동 조회 | contract.js onLoad |
| 4 | 9 | search 모델에 SCH_SIT_CD, SCH_SIT_NM, CORP_NM 선언 여부를 실화면 네트워크 본문으로 확인 | 선언 없이 동작하면 조치 불필요 |
| 5 | 21~23 | 신규 추가 흐름과 현장선택 다이얼로그(`getGrd_Contract26SiteSel`) 구현 | 서버 측은 준비됨 |

## 5. 결론

- 조회조건 입력 요소(법인 필수·기억, 현장 파인더, CHK 기본값)와 조회·변경계약관리 이동은 구현됨
- 조건 변경 이벤트에 따른 초기화·현장 비움·법인 종속 필터·진입 파라미터는 미구현으로, 항목 13, 14, 4, 8이 영향이 큼
- 항목 9는 코드만으로 판단할 수 없어 실화면 확인이 필요함
- 이번 대조에서 contract26.js를 포함한 어떤 코드도 수정하지 않음
