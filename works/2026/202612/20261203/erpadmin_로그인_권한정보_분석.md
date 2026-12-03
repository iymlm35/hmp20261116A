# erp-h `erpadmin` 로그인 후 권한 정보 입수·분석

- 작성일: 2026-12-03
- 대상: erp-h 개발 서버 `http://localhost:8080/` (시스템 `ERP` · vPlusERP · profile `local`)
- 계정: `erpadmin` (이미 Aside 브라우저로 로그인 완료된 세션을 그대로 사용)
- 목적: 로그인 후 메뉴·프로그램 실행/접근 권한이 화면에 어떤 모양으로 내려오는지 입수하고, 그 의미를 분석한다.

---

## 1. 요약

| 항목 | 값 |
|---|---|
| 사용자 유형 | `EMPLOYEE` · 회사 `HS`(휴먼건설) · 부서 `HS1910`(IT팀) · 위치유형 `HEAD_OFFICE` |
| 관리자 플래그 | `systemAdmin=true`, `bizAdmin=true` |
| 세션에 실린 역할 | 12개 (아래 3절) |
| 화면에 내려온 메뉴 | 최상위 5그룹 · 메뉴 노드 456개 · **실행 가능 프로그램(리프) 361개** |
| 등급(authLevel) 분포 | 3(관리) 339 · 2(입력·저장) 11 · 1(조회) 11 |
| 활성 서비스 ID (`enabledServiceIds`) | 622개 (리프 361개는 전부 이 안에 포함) |
| 활성 업무그룹 (`enabledBizGroups`) | 34개 |
| 테넌트 | `DEFAULT` · `STANDALONE` · capability 3개 (`ORG_ASSIGNMENT_MULTI`, `MULTI_STRUCTURE`, `PARTNER_MGMT`) |
| 개인정보 | `privacyLevel=NONE` · `privacyReleased=true` · `allowPrivacyView=false` |

한 줄 결론: erpadmin 은 시스템관리자 역할(`SYS_ADMIN`)을 포함한 12개 역할의 합집합 권한을 가지며, 화면에 보이는 프로그램 361개 중 94%(339개)가 관리 등급(3)이다. 등급 1·2로 제한되는 프로그램은 대부분 개인(마이페이지·결재·소통) 메뉴다.

---

## 2. 권한 정보를 어디서 얻었나 (입수 경로)

로그인 후 메뉴 호출은 `POST /sys/menu/list` 한 번이며, 그 응답이 전역 객체 `window.app` 에 들어간다. 이 문서의 브라우저 쪽 수치는 새 요청 없이 `app` 객체를 읽어 얻었다.

| 입수원 | 내용 |
|---|---|
| `app.user` | 사용자·조직·`systemAdmin`/`bizAdmin`·`roles[]`(역할ID·역할명) |
| `app.menu.menuTree` | 사용자에게 열린 메뉴 트리. 리프마다 권한 필드(5절) 포함 |
| `app.menu.enabledServiceIds` | 이 사용자에게 열린 서비스 ID 목록 (622) |
| `app.menu.enabledBizGroups` | 활성 업무그룹 (34) |
| `app.menu.tenantCapabilities`, `orgComplexity` | 테넌트 capability · 운영모드 |
| `app.system.features` | 기능 스위치(화면 저장·소스편집·AI 등) |
| `app.system.titleBarActions` | 타이틀바 액션 3개 (메뉴메모 · 소스편집 · UAT리포트) |
| `app.privacy*` | 개인정보 마스킹 판정값 |
| 서버 DB `HMP.role_service` / `HMP.user_role` | 위 값이 맞는지 대조(7절) |

참고
- `/sys/menu/list` 는 **GET 불가(POST 전용)**. 확인용으로 GET 을 한 번 보냈더니 `HttpRequestMethodNotSupportedException` 이 났고 `LOG_ERROR` 에 `errorId 272238` 이 한 건 적재되었다(내 확인 호출 때문이며 업무 영향 없음).
- `sessionStorage.accessToken`(JWT 3부분)이 있고 쿠키 값은 없다. `app.user.loginKey` 는 세션 식별값이라 이 문서에 적지 않았다.

---

## 3. 사용자·역할

### 3-1. 세션에 실린 역할 12개 (`app.user.roles[0]`, 조직 `DEPT/HS1910`)

| role_id | 역할명 | DB `user_role` 에서 확인 | DB 부여 서비스 수 |
|---|---|---|---|
| 10000 | 공통권한(전사) | O (2026-11-12 시작) | 22 |
| 10010 | 공통권한(본사) | O | 10 |
| BIZ_COMMON | 공통(전원·업무) | O | 19 |
| CS_ADMIN | 하자 업무관리자 | **X** | 80 |
| CS_APRV_01 | 하자 비용 승인 | **X** | 13 |
| CS_COMMON | 하자 공통 | O (2026-12-03 시작) | 5 |
| CS_MNG_01 | 하자 주관(품질관리팀) | **X** | 78 |
| CS_MNG_02 | 하자 지원(건축·토목 지원팀) | **X** | 38 |
| CS_VIEW_01 | 하자 조회 | O | 44 |
| group_dev | 개발자 | O (2026-11-24 시작) | 35 |
| SYS_ADMIN | 시스템관리자 | O (2026-11-09 시작) | 587 |
| SYS_COMMON | 공통(전원·플랫폼) | O | 59 |

- 전부 `grant_type=ASSIGN`, 종료일 없음.
- `roleId` 단일값은 `10000`(대표 역할). 헤더 기능 스위치 `roleSwitch=true` 이므로 역할 전환 UI 가 열려 있다.

### 3-2. 미해결 — 역할 12개 vs `user_role` 8행

세션에는 12개 역할이 있는데 `HMP.user_role`(user_id=erpadmin, system=ERP)에는 8행뿐이다. 빠진 4개(CS_ADMIN · CS_APRV_01 · CS_MNG_01 · CS_MNG_02)는 다른 경로(겸직·조직배정·직무연동·위임 등)로 얻는 것으로 보이나 **이 조사에서는 경로를 확정하지 못했다.** 다만 이 4개가 실제로 효력이 있다는 증거는 있다 — 메뉴의 `cs_ordDtls`(발주 내역)는 등급 2 + 5개 허용 전부 `true` 인데, 8개 역할에는 이 서비스 부여가 없고 `CS_ADMIN`(2)·`CS_MNG_01`(2)·`CS_APRV_01`(1)의 합산과 정확히 맞는다.

- 확인 필요: `COB03 사용자` / `ca-user-role` / `COD20 (권한현황) 사용자-권한그룹` 화면에서 erpadmin 의 역할 출처를 보면 바로 풀릴 것이다.

---

## 4. 메뉴 접근 범위

### 4-1. 최상위 5그룹

| 그룹 | key | 리프(프로그램) 수 | 등급 1 | 등급 2 | 등급 3 | 비고 |
|---|---|---|---|---|---|---|
| 공통 | `CO` | 40 | 0 | 0 | 40 | 기초정보·권한관리·권한이력·커뮤니티·공통기능·시스템관리 |
| 공사 | `CM` | 68 | 0 | 0 | 68 | 5개 허용 전부 `true` (68/68) |
| 하자 | `MENU_CS` | 61 | 1 | 1 | 59 | 모바일 지원 4건 포함 |
| 시스템 | `MENU_COMMON_ADMIN` | 170 | 0 | 0 | 170 | 보안·운영·개발도구 등 |
| 개인 | `MENU_COMMON` | 22 | 10 | 10 | 2 | 마이페이지·결재·문서·소통·AI |
| **합계** | | **361** | **11** | **11** | **339** | |

- 화면 상단 모듈탭은 `공통 / 공사 / 하자 / 시스템` 4개이며, `개인` 그룹은 탭이 아니라 별도 진입(사용자 메뉴·즐겨찾기 등)으로 쓰이는 것으로 보인다(탭 노출 방식은 미확인).
- 시스템 그룹 하위 중 큰 것: 개발도구 39 · 보안 23 · 운영·로그 22 · 플랫폼 19 · 연동 14 · AI 11.
- 하자 그룹 하위 중 큰 것: 하자 등록 및 처리 42(현황조회 18) · 하자보수비 12.

### 4-2. 메뉴 트리에는 없지만 열려 있는 서비스

`enabledServiceIds` 622개 중 **261개는 메뉴 리프가 아니다.** 예: `user-program`, `user-info`, `ai-agent`, `role`, `manual`, `screen-share`, `menu-memo-popup`, `COZ0901` 등 — 팝업·하위 화면·API 서비스로 추정. 화면 클라이언트 판정 `app.hasService(id)` 는 이 목록 포함 여부만 본다(메뉴에 없어도 `true`).

### 4-3. 업무그룹 34개 (`enabledBizGroups`)

`CM`, `CS`, `AI`, `AI_ADMIN`, `AI_ASSIST`, `APPROVAL`, `APR_GW`, `APR_INTERNAL`, `BI`, `COLLAB`, `CONTENT`, `CNT_BOARD`, `CNT_SURVEY`, `DEVTOOLS`, `DEVT_BUILDER`, `DEVT_CONVERT`, `DEVT_OPS`, `DEV_TEST`, `EAI`, `EAI_INTERFACE`, `EAI_SYNC`, `OPSTOOLS`, `OPS_INSPECT`, `OPS_MONITORING`, `PMO`, `PMO_PROJECT`, `SDOC_EDITOR`, `SDOC_EDMS`, `SDOC_EFORM`, `SDOC_RECORDS`, `SDOC_SECURITY`, `SMART_DOC`, `TKT_INQUIRY`, `WORKFLOW`

---

## 5. 프로그램별 권한 필드 의미와 분포

리프 노드가 갖는 권한 관련 필드:

| 필드 | 의미 | 서버 근거 |
|---|---|---|
| `authLevel` | 권한 등급 1·2·3 (서버는 `>=` 이면 허용). 1=조회, 2=입력·저장, 3=관리 | `@AuthLevel(N)` / `@Auth(authLevel=N)`. 2 미만이면 그리드 편집·폼 입력을 프레임워크가 자동 잠금 |
| `allowFileUpload` · `allowFileDownload` | 파일 올리기 · 내려받기 허용 | `role_service.allow_file_*` |
| `allowExcelImport` · `allowExcelExport` | 엑셀 가져오기 · 내보내기 허용 | `role_service.allow_excel_*` |
| `allowPrint` | 인쇄 허용 | `role_service.allow_print` |
| `channel` | `DESKTOP` / `ALL`(모바일 겸용) | — |
| `mobileMode` | `VIEW` / `FULL` (모바일 동작 수준) | — |
| `entryPoint` | 헤더 진입점 서비스 표시 | — |

(근거 규칙: `products-erp-h/.github/instructions/hmp-java.instructions.md` 「권한」, `hmp-pagedef.instructions.md` TB-P10/P11, `hmp-platform.instructions.md`.)

### 5-1. 분포 (리프 361개)

| 필드 | true | false |
|---|---|---|
| allowFileUpload | 324 | 37 |
| allowExcelImport | 326 | 35 |
| allowFileDownload | 336 | 25 |
| allowPrint | 337 | 24 |
| allowExcelExport | 329 | 32 |

- 5개 허용이 모두 `true` 인 프로그램: 324개 · 5개 모두 `false` 인 프로그램: 21개 (그중 등급 3 이면서 전부 false 20개).
- `channel`: `DESKTOP` 357 · `ALL` 4 (아래 5-4).
- 리프 `module` 값은 전부 `app`.

### 5-2. 조회 전용(등급 1) 11개 — 편집 자동 잠금 대상

`db_dashBoardCS`(하자 대시보드) · `common-my-page`(내 정보) · `common-approval`(결재함) · `common-doc-version`(내 문서 이력) · `common-notice`(공지사항) · `common-library`(자료실) · `common-general`(자유게시판) · `common-faq`(FAQ) · `common-address-book`(주소록) · `common-org-chart`(조직도) · `common-agreement`(동의서)

→ 모두 파일 다운로드·인쇄만 허용, 업로드·엑셀·가져오기 불가.

### 5-3. 입력·저장(등급 2) 11개

`cs_ordDtls`(발주 내역) · `common-preference`(개인설정) · `common-calendar`(캘린더) · `common-approval-dlg`(결재 위임) · `common-approval-tpl`(결재선 템플릿) · `common-doc-list`(내가 만든 문서함) · `common-sheet`(시트) · `ca-eform-list`(전자 양식) · `common-inquiry`(문의) · `ai-briefing`(AI 브리핑) · `common-ai-chat`(AI 어시스턴트)

→ `common-sheet`(다운로드·인쇄·엑셀내보내기만)와 `ca-eform-list`(허용 전부 없음)를 제외하면 5개 허용이 모두 `true`.

### 5-4. 모바일 겸용(`channel=ALL`) 4개 — 모두 하자 그룹

| 프로그램 | 이름 | mobileMode |
|---|---|---|
| `cs_chkSch` | 점검일정 | VIEW |
| `cs_tnhFile` | 표준인수인계파일등록 | FULL |
| `cs_wrkCmplMng` | 작업관리 | FULL |
| `cs_dealAcp` | 하자 접수 및 처리대장 | FULL |

`entryPoint` 가 붙은 프로그램: `common-approval`(결재함) · `common-inquiry`(문의) · `common-ai-chat`(AI 어시스턴트).

### 5-5. 권한관리 계열의 허용 제한 (등급 3 이지만 부가기능은 막힘)

| 프로그램 | 이름 | 허용(U/I/D/P/X) |
|---|---|---|
| COB01 | 권한그룹 | 전부 불가 |
| COB05 | 메뉴권한 | 엑셀 가져오기·내보내기만 |
| COB08 | 직무연동 | 전부 불가 |
| COA04 | 사용자겸직정보 | 전부 불가 |
| COD30 | (권한현황) 권한그룹-메뉴 | 전부 불가 |
| COZ04 | 메뉴정보 | 가져오기·인쇄·내보내기 |

(U=업로드, I=엑셀가져오기, D=다운로드, P=인쇄, X=엑셀내보내기)

→ 전부 불가인 프로그램(총 20개)에는 `sys-ca-numbering-rule`·`ca-access-policy`·`ca-auth-item-pattern`·`test-*`·`ai-plan-approval` 등 관리·설정성 프로그램이 많다.

---

## 6. 기능 스위치·기타 화면 권한

### 6-1. 개인정보 마스킹 (`app.privacy*`)

| 값 | 의미(소스 `privacyCanEdit`/`privacyCanUnmask` 기준) |
|---|---|
| `privacyLevel = NONE` | 현재 화면 문맥의 등급 |
| `privacyReleased = true` | 마스킹 해제 상태로 판정 → `privacyCanEdit()` 가 true, `privacyCanUnmask()` 는 false(해제할 대상이 없음) |
| `allowPrivacyView = false` | — |
| `privacyColumns` | 마스킹 대상 컬럼명 25종(전화·생년월일·주소·이메일·주민번호·계좌 등) |

주의: DB `role_service.privacy_level` 은 erpadmin 부여 중 15건이 `EDIT` 이고 나머지는 `NONE` 이다. 화면 값(`NONE`)은 서비스별 값이 아니라 현재 문맥값이므로, 개별 화면에서 `EDIT/VIEW` 가 어떻게 적용되는지는 화면별로 봐야 한다(미확인).

### 6-2. 기능 스위치 (`app.system.features`) — 주요 항목

켜짐: 역할전환 · 비밀번호변경 · 결재 · 알림 · 화면저장(최대 20개·7일) · 작업공간저장(최대 5개·30일) · 화면이전 · UI빌더 · 화면빌더 · **소스편집** · 단위테스트 · 개발자포털 · AI(채팅·코딩지원·RAG 적재·에이전트) · 메뉴메모 · 음성 · 영상통화 · 문의 · 매뉴얼 · PWA · 전체화면
꺼짐: 화면공유(`screenShare`) · 영상녹화 · 스페이스전환 · CI이벤트 · 헤더압축

> `app.hasFeature(id)` 는 위 스위치가 아니라 **업무그룹**(`enabledBizGroups`) 포함 여부를 본다. `app.hasFeature('sourceEdit')` 가 false 로 나오는 것은 이 때문이며 소스편집 스위치는 켜져 있다.

### 6-3. 타이틀바 액션 3개

| id | 기능 스위치 | 동작 |
|---|---|---|
| `menu-memo` | `menuMemo` | 내 메모 / 공유 메모 팝업 |
| `source-edit` | `sourceEdit` | 소스 편집 도구창 (그룹 dev) |
| `test-uat-report` | `unitTest` | UAT 리포트 팝업 (그룹 dev) |

### 6-4. 테넌트·조직

- `tenantId=DEFAULT`, `operationMode=STANDALONE`, 모듈 상태 `APP=UP`
- 단일 시스템(`single=true`), 다중 테넌트 아님(`isMultiTenant=false`)
- capability: `ORG_ASSIGNMENT_MULTI`(다중 조직배정) · `MULTI_STRUCTURE` · `PARTNER_MGMT`(협력사 관리)

---

## 7. 서버 DB 대조 (`HMP.role_service` / `HMP.user_role`)

### 7-1. 합산 규칙 검증

메뉴 응답의 리프 값은 **역할별 부여의 합집합**과 일치한다 — `authLevel` 은 역할 중 최댓값, `allow*` 는 하나라도 `Y` 면 `true`.

| 서비스 | 메뉴 응답 | DB 역할별 부여 | 일치 |
|---|---|---|---|
| COA01 공통코드 | 3 · 5개 전부 true | SYS_ADMIN:3, group_dev:1 | O |
| COB05 메뉴권한 | 3 · 가져오기·내보내기 | SYS_ADMIN:3, group_dev:1 (xls_imp/exp=Y) | O |
| COB01 권한그룹 | 3 · 전부 false | SYS_ADMIN:3, group_dev:1 (전부 N) | O |
| COZ04 메뉴정보 | 3 · 가져오기·인쇄·내보내기 | group_dev:3, SYS_ADMIN:3 | O |
| common-notice | 1 · 다운로드·인쇄 | BIZ_COMMON:1, 10000:1 | O |
| common-approval | 1 · 다운로드·인쇄 | SYS_COMMON:1 | O |
| db_dashBoardCS | 1 · 다운로드·인쇄 | group_dev:1, CS_VIEW_01:1 | O |
| ca-role-request | 3 · 엑셀내보내기만 | 10000:2, BIZ_COMMON:2, SYS_COMMON:2, SYS_ADMIN:3 | O |
| cs_ordDtls | 2 · 5개 전부 true | CS_ADMIN:2, CS_MNG_01:2, CS_APRV_01:1 (3-2 참고) | O (8개 역할 기준으로는 부여 없음) |

→ 9개 대표 서비스 전부 일치. 전체 361개를 일일이 대조한 것은 아니다.

### 7-2. 서비스 수 비교

| 집계 | 개수 |
|---|---|
| 메뉴 리프 | 361 |
| 화면 `enabledServiceIds` | 622 |
| DB 8개 역할(`user_role` 기준) 부여 서비스 distinct | 678 |
| DB 12개 역할(세션 기준) 부여 서비스 distinct | 712 |

화면의 622 가 DB 합산(712)보다 90개 적다. 활성 업무그룹·테넌트·서비스 사용여부 등으로 걸러졌을 가능성이 있으나 **걸러지는 기준은 확인하지 못했다.**

### 7-3. 데이터 범위(`data_scope`)·개인정보 등급 — 메뉴 응답엔 없음

erpadmin 이 가진 부여 레코드(8개 `user_role` 기준) 분포:

| data_scope | privacy_level | auth_level | 건수 |
|---|---|---|---|
| ALL | EDIT | 2 | 3 |
| ALL | EDIT | 3 | 12 |
| ALL | NONE | 1 | 70 |
| ALL | NONE | 2 | 37 |
| ALL | NONE | 3 | 538 |
| PERSONAL | NONE | 2 | 3 |
| SELF | NONE | 1 | 96 |
| SELF | NONE | 2 | 10 |
| SELF | NONE | 3 | 12 |

- 같은 서비스를 여러 역할로 받으므로 건수는 서비스 수가 아니라 역할×서비스 행 수다.
- **`data_scope`(ALL / SELF / PERSONAL)는 메뉴 응답(`menuTree`)에 실리지 않는다.** 데이터 범위는 서버가 서비스 쪽에서 판정하는 별개 축이어서, 이 분석(브라우저 입수)만으로는 erpadmin 이 서비스마다 어느 범위(전사/본인)를 보는지 알 수 없다.

---

## 8. 관찰 사항 (개선·확인 후보)

1. **서버 오류 응답에 스택트레이스·SQL 이 그대로 내려온다.** GET 오류 응답 본문에 `stackTrace` 와 `sqlQuery`(`select next value for HMP.log_error_log_id_seq`)가 포함되었다. 현재 profile 이 `local` 이라 개발 설정일 가능성이 높으니, 운영 profile 에서 `detail` 이 빠지는지 확인할 것.
2. **`sessionStorage.accessToken` 에 JWT 900자가 저장**되어 있다(쿠키 없음). 스크립트가 읽을 수 있는 위치이므로 XSS 방어·토큰 수명 정책과 함께 점검 대상.
3. **클라이언트 판정은 fail-open** — `app.hasService` · `app.tenant.has` 모두 목록이 비어 있으면 `true` 를 돌려준다(소스 주석에 의도로 명시). 실제 차단은 서버(`@AuthLevel` / `role_service`)가 해야 하며, 이번에는 서버 차단(403) 동작을 직접 시험하지 않았다.
4. 세션 역할 12개와 `user_role` 8행의 차이(3-2) — 역할 출처 확인 필요.
5. `serviceId` 와 `programId` 가 다른 리프가 많다(예: `COB01` → `auth-group`, `ca-employee` → `employee`). 메뉴 키(서비스) 기준 부여와 화면(프로그램) 기준 URL 이 갈리므로, 권한 점검 시 두 축을 혼동하지 않을 것.
6. 중복 후보 — 메뉴 라벨이 같은 `sys-ca-code-request` 와 `code-request`(둘 다 「코드 등록 요청 관리」), `ca-network-access-policy` 와 `ca-net-access-policy`(둘 다 programId `network-access-policy`). 권한을 부여할 때 어느 쪽이 실제 노출되는지 확인 필요.

---

## 9. 한계

- 읽기 전용으로 입수·대조만 했다. 화면 실행·저장·삭제나 403 확인 같은 **실제 차단 시험은 하지 않았다.**
- 입수 시점은 2026-12-03 16:26 로그인 세션이다. 이후 `user_role`/`role_service` 변경은 재로그인 전까지 세션에 반영되지 않는다.
- DB 대조는 대표 9개 서비스와 집계 수치만 했다. 전수 대조는 하지 않았다.
- 하자(CS) 업무 데이터의 조직·현장별 범위 제한(`data_scope`, 부서 기반 필터)은 분석 범위 밖이다.
- 원본 덤프(메뉴 트리 JSON)는 임시 폴더에만 두었고 이 폴더에는 저장하지 않았다. 필요하면 다시 뽑을 수 있다.
