# COB01권한그룹_권한그룹그리드상세

- 이동: [3.1 COB01 권한그룹의 UI 요소](3.1_COB01_권한그룹.md#312-ui-요소) · [화면 인덱스](../화면별_UI요소_이벤트_다이어그램.md#3-화면별-ui-요소와-이벤트) · [문서 개요](../화면별_UI요소_이벤트_다이어그램.md#1-문서-개요)

## 화면구성

![COB01 권한그룹 그리드 (총 11건: 머리 행 4개와 그룹 행 7개)](images/COB01_group_grid.png)

### 컬럼 설명

- 열 정의: [auth-group.js:577-592](../../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L577-L592), 행 조립: [AuthGroupService:83-122](../../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/AuthGroupService.java#L83-L122)
- 열 머리글의 빨간 별표(*)는 필수 입력 표시임

| 열(캡처 머리글) | 필드 | 구분 | 표시 값과 원천 | 편집 |
|---|---|---|---|---|
| No. | 없음(그리드가 자동 표시) | 보조 | 행 순번. 머리 행도 1행으로 셈 | 불가 |
| 상태 | 없음(그리드가 자동 표시) | 보조 | 변경 표식. 저장 전에 추가, 수정, 삭제한 행에 표시됨 | 불가 |
| 삭제 | 없음(삭제 체크) | 보조 | 삭제할 행을 표시하는 체크. 저장할 때 삭제 확인창이 뜨고 서버에서는 삭제 행이 있으면 레벨 3 이 필요함 | 그룹 행만. 머리 행은 체크가 취소됨([auth-group.js:477](../../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L477-L485)) |
| *명칭 | roleName | 핵심 | 그룹 행은 `role.role_name`. 머리 행은 공통코드 `CMN_ROLE_GROUP` 의 코드명. 머리 행 앞의 접기·펼치기 아이콘으로 그 아래 그룹 행을 접음 | 그룹 행만, 필수 |
| *코드 | roleId | 핵심, 키 | `role.role_id`. 머리 행은 빈 값 | 신규 행만, 필수 |
| 비고 | description | 보조 | `role.description` (500자까지) | 그룹 행 |
| 사용 | useYn | 보조 | `role.use_yn` 체크(Y 사용, N 미사용) | 그룹 행 |
| 개인정보 조회 허용 | allowPrivacyView | 보조 | `role.allow_privacy_view` 체크. 개인정보 마스킹을 풀어 주는 그룹 속성 | 이 화면에서는 불가(읽기 전용) |

- 캡처에 보이지 않는 열: 유형(roleGroup)은 숨김 열이며 `role.role_group` 값(CO, DT, DY, SR)을 가짐
- 머리글 아래의 입력 줄(× 표시)은 명칭, 코드, 비고, 사용, 개인정보 조회 허용 열의 필터 입력 칸임
- 같은 열의 전체 설명과 코드 출처는 [3.1 COB01 권한그룹의 3.1.2.2](3.1_COB01_권한그룹.md#3122-권한그룹-그리드-캡처-2-6) 에도 있음

## 확인 내용

- 대상: 위 캡처의 No. 1, 7, 10, 11행(level 1 머리 행)
- 결론: 이 4개 행은 `role` 표의 행이 아니라 서버가 유형 목록으로 만들어 내는 표시용 행이며, 이름만 공통코드 `CMN_ROLE_GROUP` 에서 옴

| 단계 | 확인한 곳 | 확인 결과 |
|---|---|---|
| 1. 화면 | 캡처 No. 1, 7, 10, 11행, [auth-group.js:467-470](../../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L467-L470) | 코드, 사용, 개인정보 칸이 비어 있고 삭제 체크가 비활성임. 머리 행(level 1)은 읽기 전용으로 처리됨 |
| 2. 서버 응답 | `group-list` 의 [AuthGroupService:86-100](../../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/AuthGroupService.java#L86-L100) | 유형 목록 CO, DT, DY, SR(복사 대화상자는 CO, DT, DY, RO)을 코드에 고정해 두고 유형마다 머리 행 1개를 만듦. roleId 는 빈 값, nodeKey 는 H:유형, level 은 1. 그 유형의 그룹이 0건이어도 머리 행이 나오므로 현장권한과 검색권한이 빈 채로 보임 |
| 3. 이름 해석 | [CodeNameResolver:43-60](../../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/CodeNameResolver.java#L43-L60) | 공통코드 `CMN_ROLE_GROUP` 의 `code.code_name` 을 기본으로 읽고 사용자 언어의 `code_i18n.code_name` 으로 덮어씀. 둘 다 없으면 코드값(CO 등)이 그대로 보임 |
| 4. DB 코드 | 개발 DB `code_group`, `code`, `code_i18n` (2026-12-04 조회) | 코드그룹 CMN_ROLE_GROUP(권한그룹 유형, 사용 Y). `code` 5건: CO 공통권한(정렬 1), DT 본사권한(2), DY 현장권한(3), SR 검색권한(4), RO 역할그룹(5). `code_i18n` 15건(ko, en, ar 각 5건). en 이름은 Common Permission, Headquarters Permission, Site Permission, Search Permission, Role Group |
| 5. 최초 입력 | 설치 스크립트 [24_auth_group_menu.sql:10-25](../../../../../../platform-hmp/core/src/main/resources/db/module/core/install/common/24_auth_group_menu.sql#L10-L25) | 코드그룹 1건(owner CORE), 코드 5건, ko·en 번역 10건을 넣는 신규 설치용 스크립트. ar 번역은 이 스크립트에 없는데 개발 DB 에는 있으므로 다른 경로로 들어온 것이며 그 경로는 확인하지 못함 |
| 6. 건수 대조 | 개발 DB `role` 집계(시스템 ERP) | CO 5건, DT 2건, RO 11건, DY·SR 0건. 화면의 총 11건은 머리 행 4 + CO 5 + DT 2 와 일치함. RO 11건은 COB02 에서만 보임 |

- 이름을 바꾸려면: `CMN_ROLE_GROUP` 의 `code.code_name` 과 언어별 `code_i18n.code_name` 을 고침. 공통코드 화면(서비스 COA01, ca-code)이 같은 표를 다루는 화면이지만, 그 화면에서 이 코드그룹이 편집 가능한지는 확인하지 않음
- 머리 행 종류를 늘리거나 빼려면: 코드만으로는 안 되고 서버의 유형 목록([AuthGroupService:89](../../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/AuthGroupService.java#L89))을 고쳐야 함. 공통코드에 코드를 추가해도 머리 행은 생기지 않음
- 언어를 바꾸면 머리 행 이름도 바뀜. 영어 사용자에게는 Common Permission 등으로 보임
- 이름 변경의 영향 범위: 이 화면의 머리 행과 기존권한 복사 대화상자의 원본 머리 행(같은 `groupList` 사용). 그룹의 유형 값(CO, DT 등)은 코드 id 이므로 이름을 바꿔도 `role.role_group` 은 변하지 않음
- 같은 코드그룹을 주석으로 가리키는 DTO 가 더 있음(`JobLinkGroupRow`, `MenuAuthRow`, `UserAuthGroupRow`). 그 화면들이 이름을 읽어 쓰는지는 확인하지 않음

---

- 이동: [3.1 COB01 권한그룹의 UI 요소](3.1_COB01_권한그룹.md#312-ui-요소) · [화면 인덱스](../화면별_UI요소_이벤트_다이어그램.md#3-화면별-ui-요소와-이벤트) · [문서 개요](../화면별_UI요소_이벤트_다이어그램.md#1-문서-개요)
