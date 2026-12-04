# 공통 > 권한관리 9개 화면 UI 요소와 조작 이벤트 다이어그램

- 작성일: 2026-12-04
- 대상: 공통 > 권한관리 9개 프로그램 (COB01 권한그룹, COB02 역할그룹, COB05 메뉴권한, COB08 직무연동, COA04 사용자겸직정보, COB00 부서별겸직정보, COB07 대시보드, COB03 사용자, COB06 사용자(모바일))
- 성격: [프로세스 및 변경 영향 분석](권한관리_9개프로그램_프로세스_영향분석.md) 의 보조 문서. 문장과 표로 적은 처리 흐름을 화면 캡처, UI 요소 표, 이벤트 표, 다이어그램으로 다시 정리함

---

## 1. 문서 개요

### 1.1 구성

| 구분 | 내용 |
|---|---|
| 1.4 | 9개 화면에 공통으로 적용되는 요소와 이벤트 패턴 (선택 연쇄, 저장 패턴) |
| 2 | 9개 화면 사이의 이벤트 연쇄 지도 |
| 3.1 ~ 3.9 | 화면별 구성. 캡처(번호 표시), UI 요소 표, 조작과 이벤트 표, 이벤트 다이어그램, 다른 화면에 미치는 영향 |
| 4 | 조작별 영향 대상과 반영 시점 요약 |
| 5 | 화면 확인 중 관찰한 사항과 확인하지 못한 항목 |

### 1.2 읽는 방법

- 캡처 이미지의 빨간 원 번호는 같은 화면 절의 `UI 요소` 표 번호와 일치함
- `조작과 이벤트` 표의 E 번호는 같은 화면 절의 다이어그램 설명과 일치함
- 표의 소스 링크는 화면 정의 파일(JS)의 해당 줄로 연결됨. 서버 처리는 [본문](권한관리_9개프로그램_프로세스_영향분석.md) 과 부록([A](부록A_COB01-02-05_분석.md), [B](부록B_COB03-08-06_분석.md), [C](부록C_COB00-COA04-COB07_분석.md)) 으로 연결됨
- 다이어그램은 mermaid 문법이며 VS Code 마크다운 미리보기(mermaid 확장 사용 시)와 GitHub, GitLab 에서 렌더링됨. 렌더링되지 않는 뷰어에서는 코드 블록 그대로 읽어도 순서 파악이 가능함
- 용어
  - 선택: 그리드 행 클릭으로 선택값(`xxxSelection`)이 바뀌는 조작
  - watch: 선택값 변경을 감시하여 하위 목록을 읽는 화면 정의의 항목
  - guard: 하위 그리드에 미저장 변경이 있으면 선택 이동 전에 확인창을 띄우는 그리드 속성
  - 서버 레벨: API 별 `@AuthLevel` 값. 1 조회, 2 추가·저장, 3 삭제·관리

### 1.3 근거와 조작 범위

- 근거
  - 화면 정의 소스 9개 (본 문서 6절 목록)
  - Aside 브라우저(erpadmin 로그인, ERP 개발 환경)에서 수집한 캡처. 캡처는 1337 x 708 화면 기준이며 왼쪽 메뉴 패널을 접은 상태임
- 수행한 화면 조작은 읽기 전용으로 한정함
  - 탭 전환, 그리드 행 선택, 사용자 더블클릭, 조회 버튼, 트리 펼침 메뉴 열기, 기존권한 복사 대화상자 열기와 닫기, 부서정보 필터 입력
  - 저장, 추가, 삭제, 체크 변경, 복사 확인은 수행하지 않음
- 이벤트 표의 동작은 소스 판독 결과이며, 캡처로 확인한 항목은 `캡처 확인` 으로 표시함. 쓰기가 필요한 동작(확인창 문구, 저장 후 재조회 결과)은 소스 기준이며 실행 검증은 하지 않음

### 1.4 화면 공통 동작

#### 1.4.1 공통 UI 요소

| 요소 | 위치 | 동작 |
|---|---|---|
| 조회 버튼 | 화면 제목줄 오른쪽 | 첫 번째 목록을 다시 읽음. 대부분 화면에서 미저장 변경이 있으면 먼저 확인창을 띄움 |
| 추가·저장 버튼 | 제목줄 또는 그리드 머리 | 권한 레벨에 따라 표시·활성이 갈림. 변경이 없으면 저장 버튼은 회색으로 비활성 |
| 상태 열 | 그리드 왼쪽 | 행 변경 표식(신규·수정·삭제). 저장 대상 행 구분에 쓰임 |
| 삭제 열 | 그리드 왼쪽 | 체크한 행이 삭제 대상으로 표시됨. 삭제 권한(레벨 3)이 있는 화면에서만 나타남 |
| 필터 행 | 그리드 머리 아래 | 열별 필터 입력. 읽어 둔 행을 걸러내며, 부서별겸직정보에서 부서코드를 입력하면 건수 표시가 1622건에서 1건으로 줄어듦(캡처 확인) |
| 트리 펼침 버튼 | 트리 그리드 머리 오른쪽 | 전체 펼치기, 전체 접기, 2레벨 펼치기, 3레벨 펼치기 메뉴가 열림 (캡처 확인) |
| 분할선(Splitter) | 패널 사이 | 패널 폭·높이 조절 |

#### 1.4.2 공통 패턴 A. 선택 연쇄

- 상위 그리드의 행을 선택하면 선택값이 바뀌고, watch 가 하위 목록을 읽어 채움
- 마스터-상세 구조를 가진 COB01, COB02, COB05, COB08, COA04, COB00, COB03 이 같은 방식임

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자
    participant G as 상위 그리드
    participant W as watch
    participant S as 서버 API
    participant D as 하위 그리드
    U->>G: 행 선택
    G->>G: guard 또는 watch 코드에서 미저장 변경 검사
    alt 미저장 변경이 있고 확인 거절
        G-->>U: 선택 이동 취소 (이전 행 복귀)
    else 변경 없음 또는 확인 승인
        G->>W: 선택값 변경 통지
        W->>S: POST 조회 API
        S-->>W: 행 목록
        W->>D: 하위 그리드 setData
    end
```

#### 1.4.3 공통 패턴 B. 저장

- 그리드의 저장 이벤트는 변경 행을 inserted, updated, deleted 로 나누어 전달함
- 화면마다 확인창 조건이 다름 (삭제 포함, 전파 행 포함, 일괄 적용 등)
- 저장이 끝나면 대부분 화면이 목록을 다시 읽어 서버 값으로 되돌림

```mermaid
flowchart TD
    A["저장 클릭 (그리드 save 이벤트)"] --> B{"변경 행 있음?"}
    B -- "없음" --> C["중단 또는 토스트 안내"]
    B -- "있음" --> D{"확인 조건 해당? (삭제, 전파, 일괄)"}
    D -- "예" --> E["확인창"]
    E -- "거절" --> Z["저장 중단"]
    E -- "승인" --> F
    D -- "아니오" --> F["POST 저장 API: inserted, updated, deleted"]
    F --> G["서버: 권한 레벨 확인, 검증, 한 트랜잭션 저장"]
    G -- "검증 실패" --> H["오류 메시지 표시, 전체 롤백"]
    G -- "성공" --> I["목록 재조회로 화면 갱신"]
```

#### 1.4.4 권한 레벨에 따른 버튼 노출

| 화면 | 레벨 조건 | 영향 받는 요소 |
|---|---|---|
| COB01 | 복사 버튼 레벨 3, 복사 확인 레벨 3 | 기존권한 복사, 복사 확인 |
| COB02 | 복사 버튼 레벨 3, 복사 확인 레벨 3 | 복사 아이콘, 복사 확인 |
| COB05 | 추가·저장 레벨 2 이상, 그리드 편집 레벨 2 이상, 삭제 레벨 3 이상 | 추가, 저장, 체크 편집, 삭제 열 |
| COB08 | 저장 레벨 3 이상, 상단 우측 그리드 편집 레벨 3 이상 | 저장, 사용 체크 |
| COA04, COB00 | 이동 버튼(↔) 레벨 2, 화면 파라미터 `EDIT_YN=0` 이면 편집 잠금 | 이동, 종료일 편집, 삭제 |
| COB07 | 삭제 열 레벨 3 이상 | 삭제 열 |
| COB06 | 화면 파라미터 `EDIT_YN=0` 이면 편집 잠금 (캡처 시점 추가·저장 비활성) | 추가, 저장, 그리드 편집 |

---

## 2. 화면 간 이벤트 연쇄 지도

- 9개 화면은 편집하는 표에 따라 세 갈래로 나뉘며, 저장 결과는 로그인 역할 계산, 셸 메뉴, API 판정, 조회범위, 로그인 홈에 연쇄됨
- 표별 쓰기 화면과 소비처 상세는 [본문 3.1](권한관리_9개프로그램_프로세스_영향분석.md#31-표별-쓰기-화면과-소비처), 화면 간 연쇄는 [본문 3.2](권한관리_9개프로그램_프로세스_영향분석.md#32-화면-간-연쇄-지도) 참조

```mermaid
flowchart LR
    subgraph SCR["편집 화면"]
        COB01["COB01 권한그룹"]
        COB02["COB02 역할그룹"]
        COB05["COB05 메뉴권한"]
        COB08["COB08 직무연동"]
        COB03["COB03 사용자"]
        COB06["COB06 사용자(모바일)"]
        COA04["COA04 사용자겸직정보"]
        COB00["COB00 부서별겸직정보"]
        COB07["COB07 대시보드"]
    end
    subgraph TBL["저장 표"]
        role[("role")]
        rs[("role_service")]
        ur[("user_role")]
        rc[("role_condition")]
        ed[("employee_dept")]
        hr[("home_service_rule")]
    end
    subgraph USE["소비처"]
        LG["로그인 역할 계산 (JWT roleIds)"]
        MN["셸 메뉴"]
        API["API 권한 판정"]
        SC["조회범위, 개인정보 마스킹"]
        HM["로그인 홈 결정"]
    end
    COB01 --> role
    COB01 --> rs
    COB01 --> ur
    COB02 --> role
    COB02 --> rs
    COB05 --> rs
    COB08 --> rc
    COB08 -. "condition_join 갱신" .-> role
    COB08 -. "저장 후 recomputeAll" .-> ur
    COB03 --> ur
    COB06 --> ur
    COA04 --> ed
    COB00 --> ed
    ed -. "재계산 이벤트 (RULE 역할)" .-> ur
    COB07 --> hr
    ur -- "재로그인, 토큰 갱신, 조직 전환 후" --> LG
    rs -- "즉시 (DB 직접 조회)" --> MN
    rs -- "최대 600초 지연 (stage, prod)" --> API
    rs --> SC
    hr -- "다음 로그인" --> HM
```

- 읽는 방법
  - 실선은 화면 저장이 표를 직접 갱신하는 경로, 점선은 서버가 저장 뒤에 추가로 수행하는 경로임
  - COB01 의 사용자 패널과 COB03, COB06 은 같은 `user_role` 을 보므로 한쪽 저장이 다른 쪽 목록에 반영됨
  - `employee_dept` 변경은 이벤트로 해당 사용자 1명의 RULE 역할을 재계산하지만, 겸직 신청 승인(erp-h)은 직접 SQL 이라 이벤트가 없음 ([위험 항목 12](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목))

---
## 3. 화면별 UI 요소와 이벤트

### 3.1 COB01 권한그룹

- 화면 정의: [auth-group.js:570](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L570) (템플릿), 처리 서버: `/sys/auth-group/*` (본문 [4.1](권한관리_9개프로그램_프로세스_영향분석.md#41-cob01-권한그룹), [부록 A](부록A_COB01-02-05_분석.md))
- 구성: 권한그룹(트리) - 메뉴사용권한(트리) - 상세권한 + 사용자의 4개 그리드와 기존권한 복사 대화상자 1개

#### 3.1.1 화면 캡처

![COB01 권한그룹 화면 (시스템관리자 그룹 선택, 사용자정보 메뉴 선택 상태)](images/COB01_main.png)

#### 3.1.2 UI 요소

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 조회 | 제목줄 버튼 | 권한그룹 목록을 다시 읽음 | 항상 사용 가능 |
| 2 | 권한그룹 | 그리드(트리) | 머리 행(공통권한, 본사권한, 현장권한, 검색권한)과 그룹 행. 열: 명칭, 코드, 비고, 사용, 개인정보 조회 허용. 총 11건(머리 행 포함) | 명칭, 비고, 사용 편집. 코드는 신규 행만 편집. 머리 행은 읽기 전용이며 삭제 체크도 막힘. 개인정보 조회 허용은 읽기 전용 |
| 3 | 기존권한 복사 | 그리드 도구 버튼 | 복사 대화상자를 엶 | 권한 레벨 3 |
| 4 | 추가 | 그리드 버튼 | 그룹 행 추가 | 선택한 머리 행 또는 그룹 행이 있어야 함 |
| 5 | 저장(그룹) | 그리드 버튼 | 그룹 변경 행 저장 | 변경 있을 때 활성 |
| 6 | 그룹 행 | 그리드 행 | 행 선택 시 메뉴사용권한과 사용자 연동. 상태 칸은 변경 표식 | 선택(single), 선택 유지 키 roleId |
| 7 | 메뉴사용권한 | 그리드(트리) | 선택 그룹의 메뉴 트리. 열: 메뉴명, 사용. 총 581건. 제목 오른쪽에 트리 펼침 버튼 | 사용 체크만 편집 |
| 8 | 저장(메뉴) | 그리드 버튼 | 메뉴 사용 변경 저장 | 변경 있을 때 활성 |
| 9 | 메뉴 행 | 그리드 행 | 행 선택 시 상세권한 연동 | 선택(single) |
| 10 | 상세권한 | 그리드 | 열: 부서구분(조직 구분), 데이터 권한, 조회, 입력, 관리, 인쇄. 개인정보 권한 열은 개인정보 처리 메뉴를 선택했을 때만 표시. 파일 업로드·다운로드, 엑셀 가져오기·내보내기 4열은 숨김. 폴더를 선택하면 제목이 상세권한(일괄)과 안내 문구로 바뀜 | 전 열 편집. 입력·관리 칸은 프로그램 최고 레벨을 넘으면 잠김. 삭제, 저장 버튼 |
| 11 | 상세권한 행 | 그리드 행 | 메뉴 1개에 대한 권한 값(캡처: 부서구분 지정 안 함, 데이터 권한 전체, 조회·입력·관리·인쇄 체크) | 셀 편집 |
| 12 | 사용자 | 그리드 | 그룹에 부여된 사용자. 열: 법인코드, 법인명, 아이디, 사용자명, 부서코드, 부서명, 시작일, 종료일, 소속구분, 등록유형 | 아이디는 신규 행만, 시작일·종료일 편집. 나머지 읽기 전용. 저장 버튼 |
| 13 | 추가(사용자) | 그리드 도구 버튼 | 사용자 선택 창(Finder, 다중 선택)을 엶 | 그룹 행이 선택되어 있어야 함 |
| 14 | 사용자 행 | 그리드 행 | 부여 1건(사용자+부서). 삭제 버튼이 없으며 해제는 종료일 입력으로 처리 | 셀 편집 |

복사 대화상자 (3번 버튼으로 열림)

![COB01 기존권한 복사 대화상자 (공통(전원·업무) 원본 선택 상태)](images/COB01_copy_dialog.png)

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 기존권한 선택 | 그리드(트리) | 복사 원본 그룹 목록(대상 그룹 제외). 열: 명칭, 코드, 사용. 총 21건 | 읽기 전용(행 선택만) |
| 2 | 원본 그룹 행 | 그리드 행 | 선택 시 복사 대상 모듈 목록을 읽음 | 선택(single). 머리 행이면 비움 |
| 3 | 복사대상 선택 | 그리드 | 원본 그룹이 가진 모듈 목록. 열: 선택, 모듈명. 캡처는 6건(공통, 공사, 공통, 하자, 시스템, 개인) | 선택 체크 편집 |
| 4 | 선택 전체 체크 | 그리드 머리 체크 | 모듈 전체 선택 | 편집 |
| 5 | 모듈 행 체크 | 그리드 셀 | 복사할 모듈 1개 선택 | 편집 |
| 6 | 확인 | 대화상자 버튼 | 복사 실행 | 권한 레벨 3 |
| 7 | 닫기 | 대화상자 버튼 | 대화상자 닫기 | 항상 사용 가능 |

#### 3.1.3 조작과 이벤트

| 번호 | 조작 | 대상(캡처 번호) | 이벤트 · 핸들러 | 호출 API | 화면 반응 |
|---:|---|---|---|---|---|
| E1 | 화면 열기, 조회 클릭 | 1 | `onSearch` [auth-group.js:149](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L149) | `POST /sys/auth-group/group-list` {} | 하위 3개 패널(메뉴, 상세권한, 사용자)을 비우고 그룹 목록 표시 |
| E2 | 그룹 행 선택 | 6 | watch `groupSelection` [auth-group.js:126](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L126) → `loadGroupDetail` [auth-group.js:326](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L326). 미저장 변경은 guard(메뉴, 상세권한, 사용자)가 확인 | `menu-list` {roleId}, `user-list` {roleId} 병렬 | 메뉴 트리(2레벨까지 펼침)와 사용자 표시. 머리 행이나 코드 없는 새 행이면 하위를 비움 (캡처 확인) |
| E3 | 메뉴 행 선택 | 9 | watch `menuSelection` [auth-group.js:130](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L130) → `loadAprc` [auth-group.js:361](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L361) | `aprc-list` {roleId, serviceId} | 사용 중인 메뉴 또는 폴더만 상세권한 표시. 폴더는 하위 값 모음을 일괄 형태로 표시 (캡처 확인) |
| E4 | 그룹 추가 | 4 | `onAddGroup` [auth-group.js:213](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L213) | 없음(화면 행 추가) | 선택 행이 없거나 머리·그룹 행이 아니면 토스트(SELECT_FIRST)로 취소. 아니면 선택한 머리 행 아래에 같은 유형, 사용 Y 로 신규 행 추가 |
| E5 | 그룹 셀 편집 | 2, 6 | `groupRowAttr` [auth-group.js:467](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L467), `onBeforeChangeGroup` [auth-group.js:477](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L477) | 없음 | 머리 행은 읽기 전용. 머리 행 삭제 체크는 취소됨 |
| E6 | 그룹 저장 | 5 | `onSaveGroups` [auth-group.js:159](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L159) | `group-save` {inserted, updated, deleted} (서버 레벨 2, 삭제 포함 3) | 삭제 행이 있으면 확인창(AUTH_GROUP_DELETE_CONFIRM, 연결된 사용자·메뉴 권한이 함께 지워짐). 저장 후 `onSearch` 로 재조회 |
| E7 | 메뉴 사용 체크 변경 | 9 | `onMenuCellEdit` [auth-group.js:486](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L486) | 없음(화면 계산) | 하위 전체 같은 값, 켜면 상위 폴더 켬, 끄면 사용 하위가 없는 상위 폴더 끔 |
| E8 | 메뉴 저장 | 8 | `onSaveMenus` [auth-group.js:171](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L171) | `menu-save` → `menu-list` → `aprc-list` | 전파로 바뀐 행 수 또는 이전 상세권한이 되살아나는 행 수가 있으면 확인창(AUTH_GROUP_MENU_SAVE_CONFIRM). 저장 후 메뉴와 상세권한 재조회 |
| E9 | 상세권한 셀 편집 | 11 | `onAprcCellEdit` [auth-group.js:437](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L437) | 없음(화면 계산) | 조회·입력·관리 연쇄, 부서구분 변경 시 데이터 범위 정리, 혼합 표시 해제, 개인정보 권한 접기 |
| E10 | 상세권한 저장 | 10 | `onSaveAprc` [auth-group.js:189](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L189) | `aprc-save` → `aprc-list` | 폴더 일괄 적용이면 대상 행 수를 확인창(AUTH_GROUP_APRC_BULK_CONFIRM)으로 표시. 저장 후 상세권한 재조회 |
| E11 | 사용자 추가 | 13 | `onAddUsers` [auth-group.js:233](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L233) | `user-depts` {userIds} (사용자 선택 창 이후) | 그룹 미선택이면 토스트. 선택한 사용자마다 소속 부서별로 행 추가(등록유형 ASSIGN, 시작일 오늘). 이미 있는 사용자+부서는 건너뜀 |
| E12 | 사용자 저장 | 12 | `onSaveUsers` [auth-group.js:203](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L203) | `user-save` {inserted, updated, deleted} (서버 레벨 2) | 저장 후 사용자 목록 재조회. 해제는 종료일 입력으로 처리 |
| E13 | 기존권한 복사 열기 | 3 | `openCopy` [auth-group.js:270](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L270) | `group-list` {mode: 'C'} | 그룹 미선택이면 토스트. 선택 그룹을 뺀 원본 후보를 표시하고 대화상자를 엶 (캡처 확인) |
| E14 | 복사 원본 행 선택 | 대화상자 2 | watch `copySrcSelection` [auth-group.js:134](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L134) → `loadCopyTargets` [auth-group.js:554](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L554) | `copy-target-list` {roleId} | 머리 행이면 비움. 아니면 모듈 목록을 선택 N 으로 표시 (캡처 확인) |
| E15 | 복사 확인 | 대화상자 6 | `doCopy` [auth-group.js:286](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L286) | `copy` {targetRoleId, rows[{sourceRoleId, serviceId}]} (서버 레벨 3) | 확장점 beforeConfirm 통과 후, 선택한 모듈이 없으면 토스트. 성공 시 대화상자를 닫고 메뉴 재조회 |
| E16 | 복사 닫기 | 대화상자 7 | `closeCopy` [auth-group.js:306](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js#L306) | 없음 | 대화상자 닫음 |

#### 3.1.4 이벤트 다이어그램

다이어그램 1. 조회와 선택 연쇄 (E1, E2, E3)

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자
    participant P as 권한그룹 화면
    participant S as 서버 /sys/auth-group
    U->>P: 화면 열기 또는 조회 클릭 (1)
    P->>S: group-list
    S-->>P: 그룹 행 (머리 행 포함)
    U->>P: 그룹 행 선택 (6)
    P->>P: guard 검사 (메뉴, 상세권한, 사용자 미저장 변경)
    par 병렬 조회
        P->>S: menu-list roleId
        S-->>P: 메뉴 트리 → 메뉴사용권한 (7)
    and
        P->>S: user-list roleId
        S-->>P: 사용자 목록 → 사용자 (12)
    end
    U->>P: 메뉴 행 선택 (9)
    P->>S: aprc-list roleId serviceId
    S-->>P: 상세권한 행 → 상세권한 (10)
```

다이어그램 2. 메뉴 사용 체크 연쇄 (E7)

```mermaid
flowchart TD
    A["메뉴 사용 체크 변경 (9)"] --> B["선택 행 값 v 확정, 직접 변경 행으로 기록"]
    B --> C["하위 모든 행을 v 로 설정"]
    C --> D{"v 는 Y?"}
    D -- "예" --> E["상위를 루트까지 올라가며 FOLDER 는 Y 로 설정, SCREEN 상위는 값 변경 없이 건너뜀"]
    D -- "아니오" --> F{"상위 FOLDER 아래에 사용 Y 행이 남아 있음?"}
    F -- "예" --> G["그 폴더부터 위쪽 변경 중단"]
    F -- "아니오" --> H["그 폴더를 N 으로 설정하고 한 단계 위로 반복"]
    E --> I["저장 클릭 시 전파 행 수, 복원 행 수를 확인창에 표시 (E8)"]
    G --> I
    H --> I
```

다이어그램 3. 상세권한 셀 편집 연쇄 (E9)

```mermaid
flowchart TD
    A["상세권한 셀 편집 (11)"] --> B{"편집한 열"}
    B -- "조회, 입력, 관리 체크" --> C["레벨 n 계산: 체크 on 이면 n, off 이면 n-1, 최소 1"]
    C --> D["조회, 입력, 관리 3칸을 레벨에 맞춰 다시 설정 (위 레벨은 아래 레벨을 포함)"]
    D --> E["저장값 authLevel 갱신, 레벨 2 이상이면 수정 허용 Y"]
    E --> F{"레벨 2 미만이고 개인정보 권한이 수정?"}
    F -- "예" --> G["개인정보 권한을 열람으로 접음"]
    B -- "부서구분" --> H{"현재 데이터 범위가 새 구분에서 허용됨?"}
    H -- "아니오" --> I["데이터 범위를 비우고 다시 고르게 함"]
    B -- "혼합 표시 열 (폴더 일괄)" --> J["혼합 목록에서 그 열을 뺌. 남은 혼합 열은 저장 때 대상별 현재값 유지"]
```

다이어그램 4. 사용자 추가, 저장, 기존권한 복사 (E11, E12, E13, E14, E15)

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자
    participant P as 권한그룹 화면
    participant S as 서버 /sys/auth-group
    U->>P: 사용자 추가 클릭 (13)
    alt 그룹 미선택
        P-->>U: 토스트 SELECT_FIRST
    else 그룹 선택됨
        P->>U: 사용자 선택 창 (다중)
        U-->>P: 사용자 선택
        P->>S: user-depts userIds
        S-->>P: 사용자별 소속 부서
        P->>P: 소속 부서마다 행 추가 (ASSIGN, 시작일 오늘)
    end
    U->>P: 사용자 저장 클릭 (12)
    P->>S: user-save
    S-->>P: 소속, 본인 부여, 시스템관리자, 직무분리 검증 후 저장
    P->>S: user-list 재조회
    U->>P: 기존권한 복사 클릭 (3)
    P->>S: group-list mode C
    U->>P: 원본 그룹 선택
    P->>S: copy-target-list roleId
    U->>P: 모듈 체크 후 확인 (6)
    P->>S: copy targetRoleId rows
    S-->>P: 대상 모듈 하위 role_service 삭제 후 원본으로 재생성
    P->>S: menu-list 재조회
```

#### 3.1.5 변경 시 다른 화면에 미치는 영향

- 그룹 추가·삭제·명칭 변경: COB03 그룹 목록, COB05 그룹 선택 창, COB08 연결 대상, 권한 현황·변경이력 화면 ([본문 5.1](권한관리_9개프로그램_프로세스_영향분석.md#51-항목-추가-시-영향), [5.2](권한관리_9개프로그램_프로세스_영향분석.md#52-속성-변경-시-영향))
- 메뉴 사용·상세권한·복사: 해당 그룹 보유자의 셸 메뉴(즉시)와 API 판정(캐시 최대 600초)
- 사용자 패널 저장: COB03 와 같은 `user_role` 을 수정하므로 COB03 목록에 반영되며, 로그인 역할은 재로그인 후 반영
- 주의: CO 유형 그룹 신규 추가는 `role_type=COMMON` 으로 생성되어 메뉴를 붙이는 순간 전원에 적용됨 ([위험 항목 2](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목))

---

### 3.2 COB02 역할그룹

- 화면 정의: [role-group.js:483](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L483) (템플릿), 처리 서버: COB01 과 같은 `/sys/auth-group/*` (본문 [4.2](권한관리_9개프로그램_프로세스_영향분석.md#42-cob02-역할그룹), [부록 A](부록A_COB01-02-05_분석.md))
- COB01 과 같은 4개 그리드 구조이며 다음이 다름
  - 그룹 그리드가 트리가 아니라 평면 목록(역할그룹 RO 유형만, 조회 시 `grpTp: 'RO'`)
  - 그룹 행 추가는 선택 행 없이 가능하며 유형 RO, 사용 Y 로 들어감
  - 사용자 그리드는 읽기 전용(추가·저장 없음)
  - 상세권한에 개인정보 권한 열이 없음
  - 복사 대화상자 제목이 권한복사이며 복사대상 열이 복사, 메뉴코드, 그룹코드

#### 3.2.1 화면 캡처

![COB02 역할그룹 화면 (하자 업무관리자 그룹 선택 상태)](images/COB02_main.png)

#### 3.2.2 UI 요소

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 조회 | 제목줄 버튼 | 역할그룹 목록을 다시 읽음 | 항상 사용 가능 |
| 2 | 역할그룹 | 그리드 | 역할그룹(RO) 평면 목록. 열: 명칭, 코드, 비고, 사용. 총 11건 | 명칭, 비고, 사용 편집. 코드는 신규 행만 편집. 추가·삭제·저장 |
| 3 | 복사 아이콘 | 그리드 도구 버튼 | 권한복사 대화상자를 엶. 이름은 툴팁으로 표시 | 권한 레벨 3 |
| 4 | 추가 아이콘 | 그리드 버튼 | 역할그룹 행 추가 | 항상 사용 가능 |
| 5 | 저장 아이콘 | 그리드 버튼 | 그룹 변경 행 저장 | 변경 있을 때 활성 |
| 6 | 그룹 행 | 그리드 행 | 행 선택 시 메뉴와 사용자 연동 | 선택(single), 선택 유지 키 roleId |
| 7 | 메뉴사용권한 | 그리드(트리) | 선택 그룹의 메뉴 트리. 열: 메뉴명, 사용. 총 581건 | 사용 체크만 편집 |
| 8 | 저장(메뉴) | 그리드 버튼 | 메뉴 사용 변경 저장 | 변경 있을 때 활성 |
| 9 | 메뉴 행 | 그리드 행 | 행 선택 시 상세권한 연동. 캡처 시점 선택 행은 첫 행(시트 편집)이며 상세권한 0건 | 선택(single) |
| 10 | 상세권한 | 그리드 | 열: 부서구분, 데이터 권한, 조회, 입력, 관리, 인쇄. 파일·엑셀 4열 숨김 | 전 열 편집, 삭제, 저장 버튼 |
| 11 | 상세권한 빈 목록 | 안내 문구 | 선택 메뉴를 이 그룹이 사용하지 않거나 상세권한 행이 없으면 조회된 데이터 없음 표시 | - |
| 12 | 사용자 | 그리드 | 그룹 보유 사용자(읽기 전용). 열: 법인코드, 법인명, 아이디, 사용자명, 직무명, 부서명, 부서코드, 직무코드. 캡처는 5건 | 편집 불가 |
| 13 | 사용자 행 | 그리드 행 | 보유자 1명. 일부 행은 법인·사용자명이 비어 있음(사용자 모델에서 찾지 못하는 부여 행으로 추정, 미확인) | 편집 불가 |

![COB02 권한복사 대화상자 (시스템관리자 원본 선택 상태)](images/COB02_copy_dialog.png)

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 권한그룹 | 그리드(트리) | 복사 원본 그룹 목록. 열: 명칭, 코드, 사용. 총 21건 | 읽기 전용(행 선택만) |
| 2 | 원본 그룹 행 | 그리드 행 | 선택 시 복사대상 모듈 목록을 읽음 | 선택(single) |
| 3 | 복사대상 | 그리드 | 열: 복사, 메뉴코드, 그룹코드. 캡처는 6건(CO, CM, MENU_BIZ_CO…, MENU_CS, MENU_COMM…, MENU_COMMON) | 복사 체크 편집 |
| 4 | 복사 전체 체크 | 그리드 머리 체크 | 모듈 전체 선택 | 편집 |
| 5 | 모듈 행 체크 | 그리드 셀 | 복사할 모듈 1개 선택 | 편집 |
| 6 | 확인 | 대화상자 버튼 | 복사 실행 | 권한 레벨 3 |
| 7 | 닫기 | 대화상자 버튼 | 대화상자 닫기 | 항상 사용 가능 |

#### 3.2.3 조작과 이벤트

| 번호 | 조작 | 대상(캡처 번호) | 이벤트 · 핸들러 | 호출 API | 화면 반응 |
|---:|---|---|---|---|---|
| E1 | 화면 열기, 조회 클릭 | 1 | `onSearch` [role-group.js:140](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L140) | `group-list` {grpTp: 'RO'} | 하위 3개 패널을 비우고 목록 표시. 열린 직후 첫 행이 자동 선택되어 메뉴 581건이 표시됨 (캡처 확인) |
| E2 | 그룹 행 선택 | 6 | watch `groupSelection` [role-group.js:117](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L117) → `loadGroupDetail` [role-group.js:260](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L260) | `menu-list` {roleId}, `user-list` {roleId} 병렬 | 메뉴 트리와 사용자 표시. 코드 없는 새 행이면 비움 (캡처 확인) |
| E3 | 메뉴 행 선택 | 9 | watch `menuSelection` [role-group.js:121](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L121) → `loadAprc` [role-group.js:295](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L295) | `aprc-list` {roleId, serviceId} | 사용 중 메뉴 또는 폴더만 표시. 그 외는 빈 목록 (캡처 확인) |
| E4 | 그룹 추가 | 4 | `onAddGroup` [role-group.js:194](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L194) | 없음 | 유형 RO, 사용 Y 로 행 추가. 선택 행 조건 없음 |
| E5 | 그룹 저장 | 5 | `onSaveGroups` [role-group.js:150](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L150) | `group-save` | 삭제 행이 있으면 확인창(AUTH_GROUP_DELETE_CONFIRM). 저장 후 재조회 |
| E6 | 메뉴 사용 체크 변경 | 9 | `onMenuCellEdit` [role-group.js:399](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L399) | 없음 | COB01 E7 과 같은 전파 규칙 |
| E7 | 메뉴 저장 | 8 | `onSaveMenus` [role-group.js:162](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L162) | `menu-save` → `menu-list` → `aprc-list` | 전파·복원 행이 있으면 확인창(AUTH_GROUP_MENU_SAVE_CONFIRM) |
| E8 | 상세권한 셀 편집 | 10 | `onAprcCellEdit` [role-group.js:371](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L371) | 없음 | COB01 E9 와 같은 규칙. 개인정보 권한 열이 없어 접기 단계 없음 |
| E9 | 상세권한 저장 | 10 | `onSaveAprc` [role-group.js:180](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L180) | `aprc-save` → `aprc-list` | 폴더 일괄이면 대상 행 수를 확인창(AUTH_GROUP_APRC_BULK_CONFIRM)으로 표시 |
| E10 | 복사 열기 | 3 | `openCopy` [role-group.js:204](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L204) | `group-list` {mode: 'C'} | 그룹 미선택이면 토스트. 원본 후보 21건 표시 후 대화상자를 엶 (캡처 확인) |
| E11 | 복사 원본 행 선택 | 대화상자 2 | watch `copySrcSelection` [role-group.js:125](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L125) → `loadCopyTargets` [role-group.js:467](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L467) | `copy-target-list` {roleId} | 모듈 6건을 복사 N 으로 표시 (캡처 확인) |
| E12 | 복사 확인 | 대화상자 6 | `doCopy` [role-group.js:220](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L220) | `copy` (서버 레벨 3) | 선택 모듈이 없으면 토스트. 성공 시 대화상자를 닫고 메뉴 재조회 |
| E13 | 복사 닫기 | 대화상자 7 | `closeCopy` [role-group.js:240](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js#L240) | 없음 | 대화상자 닫음 |

#### 3.2.4 이벤트 다이어그램

다이어그램 1. 선택 연쇄와 복사 (E1 ~ E3, E10 ~ E12)

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자
    participant P as 역할그룹 화면
    participant S as 서버 /sys/auth-group
    U->>P: 화면 열기 (1)
    P->>S: group-list grpTp RO
    S-->>P: 역할그룹 11건
    P->>P: 첫 행 자동 선택
    par 병렬 조회
        P->>S: menu-list roleId
        S-->>P: 메뉴 트리 581건
    and
        P->>S: user-list roleId
        S-->>P: 사용자 (읽기 전용)
    end
    U->>P: 메뉴 행 선택 (9)
    P->>S: aprc-list roleId serviceId
    S-->>P: 상세권한 (사용 중 메뉴 또는 폴더만)
    U->>P: 복사 아이콘 클릭 (3)
    P->>S: group-list mode C
    U->>P: 원본 그룹 행 선택
    P->>S: copy-target-list roleId
    U->>P: 모듈 복사 체크 후 확인 (6)
    P->>S: copy targetRoleId rows
    P->>S: menu-list 재조회
```

#### 3.2.5 변경 시 다른 화면에 미치는 영향

- 역할그룹은 신규 시 `role_group=RO`, `role_type=ASSIGN` 으로 만들어져 자동 합류하지 않으며 COB03 또는 COB01 사용자 패널로 부여해야 적용됨
- 메뉴 사용·상세권한·복사의 영향은 COB01 과 같음 (셸 메뉴 즉시, API 판정 최대 600초)
- 화면 서비스는 COB02 이지만 호출 URL 이 `auth-group` 이라 API 판정 앵커가 COB01 쪽에 있음. COB02 부여만 단독으로 줄 때 API 통과 여부는 미확인 ([본문 4.2](권한관리_9개프로그램_프로세스_영향분석.md#42-cob02-역할그룹), 미확인 항목 7)

---
### 3.3 COB05 메뉴권한

- 화면 정의: [menu-auth.js:250](../../../../../platform-hmp/core/src/main/resources/pages/role/menu-auth.js#L250) (템플릿), 처리 서버: 메뉴 트리 `/sys/auth-group/menu-list`, 그룹 목록·저장 `/sys/menu-auth/*` (본문 [4.3](권한관리_9개프로그램_프로세스_영향분석.md#43-cob05-메뉴권한), [부록 A](부록A_COB01-02-05_분석.md))
- 구성: 메뉴 List(왼쪽, 트리) - 권한그룹 List(오른쪽). 메뉴를 기준으로 그 메뉴를 가진 그룹을 편집하는 반대 방향 화면임

#### 3.3.1 화면 캡처

![COB05 메뉴권한 화면 (사용자정보 메뉴 선택 상태)](images/COB05_main.png)

#### 3.3.2 UI 요소

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 조회 | 제목줄 버튼 | 메뉴 트리를 다시 읽고 오른쪽 목록을 비움 | 항상 사용 가능 |
| 2 | 추가 | 제목줄 버튼 | 권한그룹 선택 창(Finder, 다중)을 엶 | 권한 레벨 2 이상. 메뉴 행이 선택되어 있어야 함 |
| 3 | 저장 | 제목줄 버튼 | 권한그룹 List 변경 행 저장 | 권한 레벨 2 이상 |
| 4 | 메뉴 List | 그리드(트리) | 열: 종류(그룹, 메뉴, 숨김), 메뉴명, 사용. 총 581건 | 읽기 전용(행 선택만). 필터 가능 |
| 5 | 트리 펼침 버튼 | 그리드 도구 버튼 | 전체 펼치기, 전체 접기, 2레벨, 3레벨 | 항상 사용 가능 |
| 6 | 메뉴 행 | 그리드 행 | 행 선택 시 그 메뉴의 권한그룹 목록을 읽음 | 선택(single). 오른쪽에 미저장 변경이 있으면 guard 확인 |
| 7 | 권한그룹 List | 그리드 | 선택 메뉴에 부여된 그룹. 열: 유형, 코드, 명칭(권한그룹 머리글 아래), 조회, 입력, 관리, 전체조회, 개인정보 권한(개인정보 처리 메뉴만 표시), 메뉴코드, 순번. 캡처는 2건 | 레벨 2 이상에서 편집, 레벨 3 이상에서 삭제 열 표시 |
| 8 | 조회·입력·관리 체크 | 그리드 열 | 레벨 체크. 입력·관리 칸은 프로그램 최고 레벨을 넘으면 잠김 | 편집(연쇄 있음) |
| 9 | 권한그룹 행 | 그리드 행 | 그룹 1개의 부여 상태. 유형, 코드는 읽기 전용, 명칭은 신규 행만 선택 창으로 입력 | 셀 편집 |

#### 3.3.3 조작과 이벤트

| 번호 | 조작 | 대상(캡처 번호) | 이벤트 · 핸들러 | 호출 API | 화면 반응 |
|---:|---|---|---|---|---|
| E1 | 화면 열기, 조회 클릭 | 1 | `onSearch` [menu-auth.js:82](../../../../../platform-hmp/core/src/main/resources/pages/role/menu-auth.js#L82) | `POST /sys/auth-group/menu-list` {} | 미저장 변경이 있으면 확인창(UNSAVED_CHANGES). 오른쪽 목록을 비우고 메뉴 트리를 2레벨까지 펼쳐 표시 (캡처 확인 581건) |
| E2 | 메뉴 행 선택 | 6 | watch `menuSelection` [menu-auth.js:67](../../../../../platform-hmp/core/src/main/resources/pages/role/menu-auth.js#L67) → `selectMenu` [menu-auth.js:184](../../../../../platform-hmp/core/src/main/resources/pages/role/menu-auth.js#L184) → `loadRoles` [menu-auth.js:200](../../../../../platform-hmp/core/src/main/resources/pages/role/menu-auth.js#L200) | `POST /sys/menu-auth/role-list` {serviceId} | 개인정보 열 표시 여부 갱신. 같은 메뉴면 건너뜀. 늦게 도착한 이전 응답은 버림. 조회·입력·관리 체크를 부여 레벨로 계산해 표시 (캡처 확인) |
| E3 | 추가 클릭 | 2 | `onAddRole` [menu-auth.js:98](../../../../../platform-hmp/core/src/main/resources/pages/role/menu-auth.js#L98) | 없음(선택 창 이후 화면 행 추가) | 메뉴 미선택이면 토스트(SELECT_FIRST). 선택한 그룹이 이미 있으면 토스트(MENU_AUTH_DUPLICATE). 아니면 사용 Y, 조회만 체크, 개인정보 NONE 으로 행 추가 |
| E4 | 조회·입력·관리 체크 변경 | 8 | `onRoleCellEdit` [menu-auth.js:232](../../../../../platform-hmp/core/src/main/resources/pages/role/menu-auth.js#L232) | 없음 | 레벨 연쇄 계산. 조회를 끄면 사용 N. 입력 이상이면 수정 허용 Y. 입력 미만에서 개인정보 수정은 열람으로 접힘 |
| E5 | 신규 행 명칭 입력 | 9 | Column finder (`fillMap` 으로 코드, 유형 채움) | 선택 창 | 명칭은 신규 행만 편집 가능 |
| E6 | 삭제 체크 | 7 (삭제 열) | 그리드 삭제 표시 | 없음 | 레벨 3 이상에서 삭제 열 표시. 저장 시 물리 삭제로 처리됨 |
| E7 | 저장 클릭 | 3 | `onSave` [menu-auth.js:131](../../../../../platform-hmp/core/src/main/resources/pages/role/menu-auth.js#L131) | `POST /sys/menu-auth/save` {inserted, updated, deleted} (서버 레벨 2, 삭제 포함 3) | 메뉴 미선택 또는 변경 없음이면 토스트(NO_CHANGES). 같은 그룹 중복이면 토스트로 중단. 저장 후 변경 표식 해제하고 오른쪽 목록 재조회 |

#### 3.3.4 이벤트 다이어그램

다이어그램 1. 선택, 추가, 저장 (E1 ~ E3, E7)

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자
    participant P as 메뉴권한 화면
    participant S as 서버
    U->>P: 화면 열기 또는 조회 (1)
    P->>S: /sys/auth-group/menu-list
    S-->>P: 메뉴 트리 (종류 변환: FOLDER 그룹, HIDDEN 숨김)
    U->>P: 메뉴 행 선택 (6)
    P->>P: guard 검사 (권한그룹 List 미저장 변경)
    P->>S: /sys/menu-auth/role-list serviceId
    S-->>P: 부여된 그룹 목록 (7)
    U->>P: 추가 클릭 (2)
    P->>U: 권한그룹 선택 창
    U-->>P: 그룹 선택
    P->>P: 중복이면 토스트 MENU_AUTH_DUPLICATE, 아니면 행 추가
    U->>P: 저장 클릭 (3)
    P->>P: 변경 없음이면 NO_CHANGES, 중복이면 중단
    P->>S: /sys/menu-auth/save 행마다 serviceId 포함
    S-->>P: 삭제, 추가, 수정, 상위 폴더 자동 켬/끔 순서로 저장
    P->>S: role-list 재조회
```

다이어그램 2. 레벨 체크 연쇄 (E4)

```mermaid
flowchart TD
    A["조회, 입력, 관리 체크 변경 (8)"] --> B["선택한 칸 레벨 n 확인: on 이면 n, off 이면 n-1"]
    B --> C["조회, 입력, 관리를 레벨에 맞춰 다시 설정"]
    C --> D{"레벨이 1 이상?"}
    D -- "예" --> E["사용 Y, 저장값 authLevel 을 레벨로 갱신"]
    D -- "아니오 (조회까지 끔)" --> F["사용 N 으로 설정"]
    E --> G["레벨 2 이상이면 수정 허용 Y, 아니면 N"]
    F --> G
    G --> H{"레벨 2 미만이고 개인정보 권한이 수정?"}
    H -- "예" --> I["개인정보 권한을 열람으로 접음"]
```

- COB01 상세권한(레벨 최소 1)과 달리 COB05 는 조회를 끄면 사용 N 이 되어 부여가 꺼짐. 같은 메뉴에서 행을 삭제하면 상세권한이 영구 소멸하므로, 일시 해제는 조회 체크를 끄는 방식이 안전함 ([본문 4.3](권한관리_9개프로그램_프로세스_영향분석.md#43-cob05-메뉴권한))

#### 3.3.5 변경 시 다른 화면에 미치는 영향

- 저장 표는 `role_service` 이며 COB01, COB02 의 메뉴사용권한과 같은 표를 수정함. 한쪽 저장이 다른 쪽 조회 결과에 즉시 반영됨
- 셸 메뉴는 즉시, API 판정은 최대 600초 후 반영됨 ([본문 5.4](권한관리_9개프로그램_프로세스_영향분석.md#54-반영-시점-요약))

---

### 3.4 COB08 직무연동

- 화면 정의: [job-link.js:180](../../../../../platform-hmp/core/src/main/resources/pages/role/job-link.js#L180) (템플릿), 처리 서버: `/sys/job-link/*` (본문 [4.4](권한관리_9개프로그램_프로세스_영향분석.md#44-cob08-직무연동), [부록 B](부록B_COB03-08-06_분석.md))
- 구성: 위쪽(직무코드 List - 그 직무의 권한그룹 List), 아래쪽(권한그룹 List - 그 그룹의 직무코드 List) 4개 그리드. 위쪽이 편집용이고 아래쪽은 역방향 조회용임

#### 3.4.1 화면 캡처

![COB08 직무연동 화면 (첫 직무 선택, 시스템관리자 그룹 선택 상태)](images/COB08_main.png)

#### 3.4.2 UI 요소

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 조회 | 제목줄 버튼 | 직무와 권한그룹 두 목록을 다시 읽음 | 항상 사용 가능 |
| 2 | 저장 | 제목줄 버튼 | 선택 직무의 그룹 연결 저장 | 권한 레벨 3 이상 |
| 3 | 직무코드 List | 그리드 | 열: 직무코드, 직무명칭, 사용, 건수(연결된 그룹 수). 총 672건 | 읽기 전용. 첫 행 자동 선택, 선택 유지 키 jobCode |
| 4 | 직무 행 | 그리드 행 | 행 선택 시 오른쪽 위 그룹 연결 상태를 읽음 | 선택(single) |
| 5 | 권한그룹 List (연결) | 그리드 | 직무와 연결 가능한 그룹(DT, DY 유형, 사용 Y). 열: 사용, 유형, 코드, 명칭, 비고. 캡처는 2건(SYS_ADMIN, group_dev) | 사용 체크만 편집(레벨 3 이상). 연결된 행은 유형·코드·명칭이 붉은 굵은 글씨 |
| 6 | 사용 체크 머리 | 그리드 머리 체크 | 전체 연결 선택·해제 | 편집 |
| 7 | 그룹 행 사용 체크 | 그리드 셀 | 그룹 1개의 연결 여부. 변경하면 상태 칸에 변경 표식 | 편집 |
| 8 | 권한그룹 List (조회용) | 그리드 | 열: 코드, 명칭, 유형, 건수(연결된 직무 수). 총 2건 | 읽기 전용. 첫 행 자동 선택 |
| 9 | 그룹 행 | 그리드 행 | 행 선택 시 오른쪽 아래에 연결된 직무를 읽음 | 선택(single) |
| 10 | 직무코드 List (역방향) | 그리드 | 선택 그룹에 연결된 직무. 열: 직무코드, 직무명칭 | 읽기 전용 |
| 11 | 빈 목록 안내 | 안내 문구 | 연결된 직무가 없으면 조회된 데이터 없음 표시(캡처의 SYS_ADMIN 은 건수 0) | - |

#### 3.4.3 조작과 이벤트

| 번호 | 조작 | 대상(캡처 번호) | 이벤트 · 핸들러 | 호출 API | 화면 반응 |
|---:|---|---|---|---|---|
| E1 | 화면 열기, 조회 클릭 | 1 | `onSearch` [job-link.js:88](../../../../../platform-hmp/core/src/main/resources/pages/role/job-link.js#L88) → `reload` [job-link.js:128](../../../../../platform-hmp/core/src/main/resources/pages/role/job-link.js#L128) | `job-list` {}, `role-list` {} | 미저장 변경이 있으면 확인창(UNSAVED_CHANGES). 선택을 초기화하고 두 목록을 읽음. 적재 후 첫 행 자동 선택이 연쇄됨 |
| E2 | 직무 행 선택 | 4 | watch `jobSelection` [job-link.js:63](../../../../../platform-hmp/core/src/main/resources/pages/role/job-link.js#L63) → `loadGroups` [job-link.js:146](../../../../../platform-hmp/core/src/main/resources/pages/role/job-link.js#L146) | `group-list` {jobCode} | 같은 직무면 건너뜀. 미저장 변경이 있으면 확인창, 거절하면 직전 직무로 선택을 되돌림. 승인하면 그룹 연결 상태 표시 |
| E3 | 그룹 사용 체크 변경 | 6, 7 | 그리드 셀 편집(별도 핸들러 없음) | 없음 | 행에 변경 표식. 저장 전까지 서버에는 반영되지 않음 |
| E4 | 저장 클릭 | 2 | `onSave` [job-link.js:96](../../../../../platform-hmp/core/src/main/resources/pages/role/job-link.js#L96) | `POST /sys/job-link/save` {jobCode, rows[{roleId, useYn}]} (서버 레벨 3) | 직무 미선택 또는 변경 없음이면 토스트(NO_CHANGES). 전체 행을 보내고 저장 후 `reload` 로 두 목록과 건수를 갱신(선택 직무 복원) |
| E5 | 아래 그룹 행 선택 | 9 | watch `roleSelection` [job-link.js:73](../../../../../platform-hmp/core/src/main/resources/pages/role/job-link.js#L73) → `loadRoleJobs` [job-link.js:155](../../../../../platform-hmp/core/src/main/resources/pages/role/job-link.js#L155) | `role-job-list` {roleId} | 그 그룹에 연결된 직무 표시. 행이 없으면 비움 (캡처 확인) |

#### 3.4.4 이벤트 다이어그램

다이어그램 1. 선택과 미저장 확인 (E1, E2, E5)

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자
    participant P as 직무연동 화면
    participant S as 서버 /sys/job-link
    U->>P: 화면 열기 (1)
    P->>S: job-list
    P->>S: role-list
    S-->>P: 직무 672건, 그룹 2건 (첫 행 자동 선택)
    P->>S: group-list jobCode
    S-->>P: 그룹 연결 상태 (5)
    P->>S: role-job-list roleId
    S-->>P: 그룹에 연결된 직무 (10)
    U->>P: 다른 직무 행 선택 (4)
    alt 오른쪽 위에 미저장 변경 있음
        P->>U: 확인창 UNSAVED_CHANGES
        alt 거절
            P-->>U: 직전 직무로 선택 복귀, 조회 안 함
        else 승인
            P->>S: group-list 새 직무
        end
    else 변경 없음
        P->>S: group-list 새 직무
    end
```

다이어그램 2. 저장과 서버 후처리 (E4)

```mermaid
flowchart TD
    A["저장 클릭 (2)"] --> B{"직무 선택됨 and 변경 있음?"}
    B -- "아니오" --> C["토스트 NO_CHANGES"]
    B -- "예" --> D["POST job-link/save: jobCode, 전체 그룹 행 roleId, useYn"]
    D --> E["서버 JobLinkService: 연결 추가 시 JOB 조건, COMPANY 조건 추가, condition_join OR 로 갱신"]
    D --> F["서버: 연결 해제 시 해당 직무 JOB 조건 삭제, 직무가 더 없으면 COMPANY 조건도 삭제"]
    D --> G["서버: DT 와 DY 혼합 연결이면 JOB_LINK_MIX_DENIED 로 거부"]
    E --> H["저장 커밋 후 recomputeAll: 모든 RULE 역할을 ACTIVE 전 사용자에 대해 재평가"]
    F --> H
    H --> I["조건 불충족 RULE 부여는 물리 삭제, 충족 사용자는 RULE 부여 생성"]
    I --> J["화면: reload 로 두 목록과 건수 갱신"]
```

#### 3.4.5 변경 시 다른 화면에 미치는 영향

- 연결 1건의 저장이 직무와 무관한 RULE 역할(공통권한 10010, 10020, group_dev 등)까지 전체 재평가를 일으킴 ([위험 항목 4](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목))
- 같은 역할에 다른 화면에서 만든 조건이 있으면 평가식이 `(A AND B) OR C` 에서 `(A OR B) AND C` 로 바뀜 ([위험 항목 5](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목))
- 캡처의 연결 가능 그룹 SYS_ADMIN 은 `role_type=ASSIGN` 이라 연결해도 조건 행만 생기고 자동 부여는 0건임 ([위험 항목 6](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목))
- 결과는 COB03 사용자 그룹 목록의 등록유형(자동)으로 나타남

---

### 3.5 COA04 사용자겸직정보

- 화면 정의: [deptCrent.js:275](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L275) (템플릿), 처리 서버: 조회 `/usr/deptCrent/*` (erp-h), 저장 `/employee-dept/save` (hmp) (본문 [4.5](권한관리_9개프로그램_프로세스_영향분석.md#45-coa04-사용자겸직정보), [부록 C](부록C_COB00-COA04-COB07_분석.md))
- 구성: 사용자정보 - 겸직정보 - 이동 버튼(↔) - 겸직부서 정보(미선택). 저장 버튼이 없고 변경 즉시 자동 저장됨

#### 3.5.1 화면 캡처

![COA04 사용자겸직정보 화면 (하자사용01 선택 상태)](images/COA04_main.png)

#### 3.5.2 UI 요소

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 조회 | 제목줄 버튼 | 사용자 목록을 다시 읽음 | 항상 사용 가능 |
| 2 | 사용자정보 | 그리드 | 열: 순번, 사용자ID, 사용자명, 보유(겸직 부서 수), 법인코드, 법인명, 부서코드, 부서명. 총 6건 | 읽기 전용. 필터 가능 |
| 3 | 사용자 행 | 그리드 행 | 행 선택 시 겸직과 미선택 부서를 읽음 | 선택(single) |
| 4 | 겸직정보 | 그리드 | 선택 사용자의 겸직 행. 열: 부서코드, 부서, 현장구분, 등록유형, 시작일자, 종료일자(화면 오른쪽 밖). 총 1건 | 종료일자만 편집(시작일자는 신규 행만). 삭제 열 |
| 5 | 겸직 행 | 그리드 행 | 겸직 1건(캡처: C3H026 초곡터널…, 현장, 수동, 시작 2026-11-26) | 상태 칸에 변경 표식 |
| 6 | 삭제 체크 | 그리드 열 | 삭제 표시 | 등록유형이 자동(A)인 행은 삭제 불가 |
| 7 | 이동 버튼 | 버튼 `↔` | 체크한 미선택 부서를 겸직으로 옮기고 즉시 저장 | 권한 레벨 2, `EDIT_YN=0` 이면 비활성 |
| 8 | 겸직부서 정보(미선택) | 그리드 | 겸직으로 걸 수 있는 부서. 열: 추가(체크), 부서코드, 부서명 등. 총 1603건 | 추가 체크만 편집 |
| 9 | 추가 체크 열 | 그리드 열 | 이동 대상 선택 | 편집 |

#### 3.5.3 조작과 이벤트

| 번호 | 조작 | 대상(캡처 번호) | 이벤트 · 핸들러 | 호출 API | 화면 반응 |
|---:|---|---|---|---|---|
| E1 | 화면 열기, 조회 클릭 | 1 | `doSearch` [deptCrent.js:126](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L126) → `getSheet1` [deptCrent.js:146](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L146) | `POST /usr/deptCrent/getGrd_UserList` {} | 겸직·미선택 패널에 변경이 있으면 확인창(WRN001) 후 사용자 목록 표시 |
| E2 | 사용자 행 선택 | 3 | watch `sheet1Selection` [deptCrent.js:104](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L104) → `get_Sheet2` [deptCrent.js:152](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L152) | `POST /usr/deptCrent/getGrdMlt_DeptCrentList` {corpCd, usrId} | 변경이 있으면 확인창(WRN001), 거절하면 직전 행으로 되돌림. 승인하면 겸직(sheet2)과 미선택 부서(sheet3)를 한 번에 표시 (캡처 확인) |
| E3 | 미선택 부서 체크 | 9 | 그리드 셀 편집 | 없음 | 로컬 선택만 바뀜. 서버 반영 없음 |
| E4 | 이동 클릭 | 7 | `btnExchange` [deptCrent.js:218](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L218) | `POST /employee-dept/save` (아래 E7 경유) | 사용자 미선택이면 중단. 직원ID가 없으면 안내(REQUIRED_FIELD_MISSING). 체크 행이 없으면 중단. 체크 부서마다 겸직 행(시작일 오늘, 종료일 3개월 뒤, 등록유형 M)을 추가하고 `autoSave` |
| E5 | 종료일 편집 확정 | 4 | `onCellEdit` [deptCrent.js:197](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L197) | E7 경유 | 종료일 열이고 사용자 입력일 때만 `autoSave` 실행 |
| E6 | 겸직 행 삭제 | 6 | `onRowsDelete` [deptCrent.js:206](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L206) | E7 경유 | 등록유형 A 포함이면 삭제 표시를 되돌리고 안내(CO_CRENT_AUTO_NOT_DELETABLE). 삭제 확인창(CS_CONFIRM_DELETE) 거절 시 되돌림. 승인 시 `autoSave` |
| E7 | 자동 저장 | 4 | `autoSave` [deptCrent.js:175](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L175) → `setSheet2` [deptCrent.js:244](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L244) | `POST /employee-dept/save` {inserted, updated, deleted} (서버 레벨 2) | 저장 중 재진입은 무시. 종료일이 비어 있으면 안내(CS_REQUIRED_ITEM) 후 서버 값으로 되돌림. 저장 후 겸직·미선택 재조회하고 사용자 행의 보유 건수 갱신 |

#### 3.5.4 이벤트 다이어그램

다이어그램 1. 사용자 선택과 겸직 추가 (E1 ~ E4, E7)

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자
    participant P as 사용자겸직정보 화면
    participant E as erp-h /usr/deptCrent
    participant H as hmp /employee-dept
    U->>P: 화면 열기 (1)
    P->>E: getGrd_UserList
    E-->>P: 사용자 6건
    U->>P: 사용자 행 선택 (3)
    P->>P: 겸직, 미선택 변경 있으면 확인창 WRN001
    P->>E: getGrdMlt_DeptCrentList corpCd usrId
    E-->>P: 겸직 목록 (4), 미선택 부서 (8)
    U->>P: 미선택 부서 체크 (9) 후 이동 클릭 (7)
    P->>P: 직원ID 확인, 체크 행마다 겸직 행 추가
    P->>H: save inserted (CONCURRENT, 시작 오늘, 종료 3개월 뒤)
    H-->>P: 저장 완료 안내 1회
    P->>E: getGrdMlt_DeptCrentList 재조회
    P->>P: 사용자 행의 보유 건수 갱신
```

다이어그램 2. 종료일 편집과 삭제 (E5, E6, E7)

```mermaid
flowchart TD
    A["겸직 행 조작 (4)"] --> B{"조작 종류"}
    B -- "종료일 편집 확정" --> F{"autoSave: 저장 중이 아님?"}
    B -- "삭제 체크" --> C{"등록유형 A (자동) 행 포함?"}
    C -- "예" --> D["삭제 표시 되돌림, 안내 CO_CRENT_AUTO_NOT_DELETABLE"]
    C -- "아니오" --> E{"삭제 확인창 승인?"}
    E -- "거절" --> D2["삭제 표시 되돌림"]
    E -- "승인" --> F
    F -- "저장 중" --> Z["무시"]
    F -- "아님" --> G{"종료일이 빈 행 있음?"}
    G -- "예" --> H["안내 CS_REQUIRED_ITEM, 서버 값으로 재조회"]
    G -- "아니오" --> I["POST employee-dept/save"]
    I --> J["재조회, 보유 건수 갱신"]
```

#### 3.5.5 변경 시 다른 화면에 미치는 영향

- 겸직 행 추가·종료·삭제는 `employee_dept` 를 수정하고, 해당 사용자 1명의 RULE 역할을 이벤트로 즉시 재계산함. 헤더 조직 Select, 로그인 기본 조직, 홈 규칙(부서 기준), COB03 사용자 목록의 겸직 행에 반영됨 ([본문 3.2](권한관리_9개프로그램_프로세스_영향분석.md#32-화면-간-연쇄-지도))
- 서버 검증에 기간 겹침 금지, 시작일 이전 종료일 금지 검사가 없음 ([위험 항목 11](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목))
- 시작일은 키(PK 일부)라 기존 행에서는 고칠 수 없고 종료일만 수정 가능함

---
### 3.6 COB00 부서별겸직정보

- 화면 정의: [deptCriteriaCrent.js:292](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L292) (템플릿), 처리 서버: 조회 `/usr/*` (erp-h), 저장 `/employee-dept/save` (hmp) (본문 [4.6](권한관리_9개프로그램_프로세스_영향분석.md#46-cob00-부서별겸직정보), [부록 C](부록C_COB00-COA04-COB07_분석.md))
- 구성: 부서정보 - (사용자정보(겸직부서) / 사용자정보(본부서)) - 이동 버튼(↔) - 사용자 List(미소속). COA04 의 부서 기준 보기이며 같은 `employee_dept` 표를 같은 저장 API 로 저장함. 저장 버튼 없이 변경 즉시 자동 저장됨

#### 3.6.1 화면 캡처

![COB00 부서별겸직정보 화면 (부서코드 C3H026 필터 후 해당 부서 선택 상태)](images/COB00_main.png)

#### 3.6.2 UI 요소

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 조회 | 제목줄 버튼 | 부서 목록을 다시 읽음 | 항상 사용 가능 |
| 2 | 부서정보 | 그리드 | 열: 순번, 법인코드, 법인명, 부서코드, 부서명, 현장구분. 열린 시점 1622건(캡처는 부서코드 필터 입력 후 1건) | 읽기 전용. 필터 가능 |
| 3 | 부서 행 | 그리드 행 | 행 선택 시 겸직·본부서·미소속 사용자를 읽음 | 선택(single) |
| 4 | 사용자정보(겸직부서) | 그리드 | 선택 부서를 겸직부서로 가진 사용자. 열: 사용자ID, 사용자명, 시작일자, 종료일자(필수). 캡처는 1건(하자사용01) | 종료일자 편집. 시작일자도 편집 가능으로 정의됨. 삭제 열 |
| 5 | 겸직 행 | 그리드 행 | 겸직 1건. 상태 칸에 변경 표식 | 셀 편집 |
| 6 | 삭제 체크 | 그리드 열 | 삭제 표시 | 등록유형 자동(A) 행은 삭제 불가 |
| 7 | 종료일자 | 그리드 셀 | 종료일. 비우면 저장 거부 | 편집 시 즉시 저장 |
| 8 | 이동 버튼 | 버튼 `↔` | 체크한 사용자를 겸직으로 옮기고 즉시 저장 | 권한 레벨 2, `EDIT_YN=0` 이면 비활성 |
| 9 | 사용자 List | 그리드 | 선택 부서에 소속되지 않은 사용자. 열: 추가(체크), 사용자ID, 사용자명, 직급, 직무명. 캡처는 5건 | 추가 체크만 편집 |
| 10 | 추가 체크 | 그리드 열 | 이동 대상 선택 | 편집 |
| 11 | 사용자정보(본부서) | 그리드 | 선택 부서가 본부서인 사용자. 열: 사용자ID, 사용자명, 직급, 직무명. 캡처는 0건 | 읽기 전용 |

#### 3.6.3 조작과 이벤트

| 번호 | 조작 | 대상(캡처 번호) | 이벤트 · 핸들러 | 호출 API | 화면 반응 |
|---:|---|---|---|---|---|
| E1 | 화면 열기, 조회 클릭 | 1 | `doSearch` [deptCriteriaCrent.js:129](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L129) → `getSheet1` [deptCriteriaCrent.js:161](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L161) | `POST /usr/getGrd_DeptList` {} | 겸직·미소속 패널에 변경이 있으면 확인창(WRN001) 후 부서 목록 표시 |
| E2 | 부서 행 선택 | 3 | watch `sheet1Selection` [deptCriteriaCrent.js:112](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L112) → `getSheet2` [deptCriteriaCrent.js:153](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L153) → `getSheet4` [deptCriteriaCrent.js:167](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L167) | `POST /usr/getGrdMlt_DeptCrentUserList` {corpCd, deptCd, hoSiteDiv}, 이어서 `POST /usr/getGrd_UnselectedUserList` 같은 본문 | 신규 행이면 건너뜀. 겸직과 본부서 목록을 한 번에 채운 뒤 미소속 사용자 목록을 채움 (캡처 확인). 선택 이동 시 확인창은 없음 |
| E3 | 사용자 체크 | 10 | 그리드 셀 편집 | 없음 | 로컬 선택만 바뀜. 서버 반영 없음 |
| E4 | 이동 클릭 | 8 | `btnExchange` [deptCriteriaCrent.js:238](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L238) | E7 경유 | 부서 미선택이거나 체크 행이 없으면 중단. 직원ID 없는 사용자가 하나라도 있으면 안내(REQUIRED_FIELD_MISSING) 후 전체 중단. 체크 사용자마다 겸직 행(시작일 오늘, 종료일 3개월 뒤, 등록유형 M)을 추가하고 `autoSave` |
| E5 | 종료일 편집 확정 | 7 | `onCellEdit` [deptCriteriaCrent.js:210](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L210) | E7 경유 | 종료일 열이고 사용자 입력일 때만 `autoSave` 실행. 시작일자 편집은 즉시 저장을 일으키지 않고 다음 `autoSave` 때 함께 전송됨 |
| E6 | 겸직 행 삭제 | 6 | `onRowsDelete` [deptCriteriaCrent.js:219](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L219) | E7 경유 | 등록유형 A 포함이면 삭제 표시를 되돌리고 안내(CO_CRENT_AUTO_NOT_DELETABLE). 확인창(CS_CONFIRM_DELETE) 거절 시 되돌림. 승인 시 `autoSave` |
| E7 | 자동 저장 | 4 | `autoSave` [deptCriteriaCrent.js:188](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L188) → `setSheet2` [deptCriteriaCrent.js:265](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L265) → `reloadCrent` [deptCriteriaCrent.js:230](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L230) | `POST /employee-dept/save` {inserted, updated, deleted} (서버 레벨 2). deptId 는 선택 부서 | 저장 중 재진입 무시. 종료일이 빈 행이 있으면 안내(CO_CTRY_GRID_REQUIRED) 후 저장하지 않음. 변경 없음이면 안내(ALR001). 직원ID 없는 행, 자동(A) 삭제는 거부. 끝나면 항상 겸직과 미소속 목록 재조회 |

#### 3.6.4 이벤트 다이어그램

다이어그램 1. 부서 선택과 사용자 이동 (E1 ~ E4, E7)

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자
    participant P as 부서별겸직정보 화면
    participant E as erp-h /usr
    participant H as hmp /employee-dept
    U->>P: 화면 열기 (1)
    P->>E: getGrd_DeptList
    E-->>P: 부서 1622건
    U->>P: 부서 행 선택 (3)
    P->>E: getGrdMlt_DeptCrentUserList corpCd deptCd hoSiteDiv
    E-->>P: 겸직 사용자 (4), 본부서 사용자 (11)
    P->>E: getGrd_UnselectedUserList
    E-->>P: 미소속 사용자 (9)
    U->>P: 사용자 체크 (10) 후 이동 클릭 (8)
    P->>P: 직원ID 확인, 체크 행마다 겸직 행 추가
    P->>H: save inserted (CONCURRENT, 시작 오늘, 종료 3개월 뒤)
    H-->>P: 저장 완료 안내 1회
    P->>E: 겸직, 본부서 재조회
    P->>E: 미소속 재조회
```

다이어그램 2. 자동 저장 판정 (E5, E6, E7)

```mermaid
flowchart TD
    A["겸직 행 조작 (4)"] --> B{"조작 종류"}
    B -- "종료일 편집 확정 (7)" --> F{"autoSave: 저장 중이 아님?"}
    B -- "삭제 체크 (6)" --> C{"등록유형 A 포함?"}
    C -- "예" --> D["삭제 표시 되돌림, 안내 CO_CRENT_AUTO_NOT_DELETABLE"]
    C -- "아니오" --> E{"삭제 확인창 승인?"}
    E -- "거절" --> D2["삭제 표시 되돌림"]
    E -- "승인" --> F
    F -- "저장 중" --> Z["무시"]
    F -- "아님" --> G{"종료일이 빈 행 있음?"}
    G -- "예" --> H["안내 CO_CTRY_GRID_REQUIRED, 저장하지 않음"]
    G -- "아니오" --> I{"직원ID 없는 행 또는 자동 행 삭제?"}
    I -- "예" --> J["안내 후 중단"]
    I -- "아니오" --> K["POST employee-dept/save"]
    H --> L["재조회로 서버 값 복원"]
    J --> L
    K --> L
```

#### 3.6.5 변경 시 다른 화면에 미치는 영향

- COA04 와 같은 `employee_dept` 를 수정하므로 COA04 사용자 행의 보유 건수, 겸직 목록, COB03 사용자 목록의 겸직 행, 헤더 조직 Select, 홈 규칙(부서 기준)에 반영됨
- 해당 사용자의 RULE 역할이 이벤트로 즉시 재계산됨. erp-h 겸직 신청 승인은 이벤트가 없어 지연됨 ([위험 항목 12](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목))
- 시작일자 열이 편집 가능으로 정의되어 있어 기존 행의 시작일을 수정하면 저장 시 `EMPLOYEE_DEPT_NOT_FOUND` 가 날 수 있음. `start_date` 가 PK 이기 때문이며 추정, 실행 미검증 ([본문 4.6](권한관리_9개프로그램_프로세스_영향분석.md#46-cob00-부서별겸직정보))

---

### 3.7 COB07 대시보드

- 화면 정의: [dashboard-auth.js:101](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js#L101) (템플릿), 처리 서버: `/sys/home-service/dashboard-auth-*` (본문 [4.7](권한관리_9개프로그램_프로세스_영향분석.md#47-cob07-대시보드), [부록 C](부록C_COB00-COA04-COB07_분석.md))
- 구성: 단일 그리드(대시보드권한 LIST). 한 행이 홈 규칙(`home_service_rule`) 최대 3행으로 저장됨

#### 3.7.1 화면 캡처

![COB07 대시보드 화면 (db_dashBoardCS 1건)](images/COB07_main.png)

#### 3.7.2 UI 요소

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 조회 | 제목줄 버튼 | 목록을 다시 읽음 | 항상 사용 가능 |
| 2 | 추가 | 제목줄 버튼 | 행 추가 | 권한 레벨 2 이상 |
| 3 | 저장 | 제목줄 버튼 | 변경 행 저장 | 변경 있을 때 활성 |
| 4 | 대시보드권한 LIST | 그리드 | 열: SEQ(행번호), 상태, 삭제, SEQ(규칙 번호), URL, 명칭, 지정우선순위(사용자, 본사 부서코드, 현장 권한그룹), 비고. 총 1건 | 규칙 번호는 읽기 전용 |
| 5 | 엑셀 내보내기 | 그리드 도구 버튼 | 목록을 엑셀로 내보냄 | 화면 내 동작(서버 호출 없음) |
| 6 | 상태 칸 | 그리드 열 | 행 변경 표식 | - |
| 7 | 삭제 체크 | 그리드 열 | 삭제 표시 | 권한 레벨 3 이상에서 표시 |
| 8 | URL | 그리드 열 | 대상 서비스(필수). 서비스 선택 창으로 입력 | 편집(Finder) |
| 9 | 명칭 | 그리드 열 | 규칙 이름(최대 100자) | 편집 |
| 10 | 지정우선순위 머리글 | 열 묶음 | 사용자, 본사 부서코드, 현장 권한그룹 세 칸을 묶음. 쉼표로 구분해 입력 | - |
| 11 | 사용자 칸 | 그리드 열 | 사용자ID 목록(최대 200자) | 편집(글자 입력) |
| 12 | 본사 부서코드 칸 | 그리드 열 | 부서코드 목록(캡처: HS1430) | 편집(글자 입력) |
| 13 | 현장 권한그룹 칸 | 그리드 열 | 권한그룹 코드 목록 | 편집(글자 입력) |
| 14 | 비고 | 그리드 열 | 메모(최대 500자) | 편집 |

#### 3.7.3 조작과 이벤트

| 번호 | 조작 | 대상(캡처 번호) | 이벤트 · 핸들러 | 호출 API | 화면 반응 |
|---:|---|---|---|---|---|
| E1 | 화면 열기, 조회 클릭 | 1 | `onSearch` [dashboard-auth.js:55](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js#L55) → `loadList` [dashboard-auth.js:88](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js#L88) | `POST /sys/home-service/dashboard-auth-list` | 미저장 변경이 있으면 확인창(UNSAVED_CHANGES_CONFIRM). 확장점 beforeSearch 통과 후 목록 표시 |
| E2 | 행 추가 | 2 | TitleBar add (store dashStore) | 없음 | 빈 행 추가. 규칙 번호는 저장 때 서버가 채움 |
| E3 | URL 선택 | 8 | Column finder (service) | 서비스 선택 창 | 대상 서비스 코드 입력 |
| E4 | 사용자, 부서, 권한그룹 칸 입력 | 11, 12, 13 | 그리드 셀 편집 | 없음 | 글자 그대로 보관. 존재 검증은 저장 때 서버가 수행 |
| E5 | 삭제 체크 | 7 | 그리드 삭제 표시 | 없음 | 레벨 3 이상에서만 가능 |
| E6 | 저장 클릭 | 3 | `onSave` [dashboard-auth.js:66](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js#L66) | `POST /sys/home-service/dashboard-auth-save` {inserted, updated, deleted} (서버 레벨 2, 삭제 포함 3) | 변경 없음이면 무반응. 삭제 행이 있으면 확인창(CONFIRM_DELETE). 확장점 beforeSave 통과 후 저장하고 목록 재조회. 홈 화면 반영은 다음 로그인부터 |
| E7 | 엑셀 내보내기 | 5 | 그리드 excelExport | 없음 | 파일명은 서비스명 |

#### 3.7.4 이벤트 다이어그램

다이어그램 1. 저장과 서버 분해 (E6)

```mermaid
flowchart TD
    A["저장 클릭 (3)"] --> B{"변경 행 있음?"}
    B -- "없음" --> Z["무반응"]
    B -- "있음" --> C{"삭제 행 포함?"}
    C -- "예" --> D{"확인창 CONFIRM_DELETE 승인?"}
    D -- "거절" --> Z
    D -- "승인" --> E
    C -- "아니오" --> E["POST dashboard-auth-save"]
    E --> F["서버 검증: 대상 서비스 존재, FOLDER 와 SECTION 아님, 사용자, 부서, role 존재"]
    F -- "실패" --> G["DASHBOARD_AUTH_UNKNOWN_CODE 등 오류, 롤백"]
    F -- "성공" --> H["처리 순서: 삭제(U, D, R 규칙 3개 삭제), 수정(upsert), 추가(다음 규칙 번호부터 upsert). 한 행은 규칙 3행으로 분해"]
    H --> I["사용자 칸: DSBD_SEQ_U, priority 30"]
    H --> J["부서 칸: DSBD_SEQ_D, priority 20"]
    H --> K["권한그룹 칸: DSBD_SEQ_R, priority 20"]
    I --> L["세 칸이 모두 비면 _U 를 use_yn N 자리 행으로 보관"]
    J --> L
    K --> L
    L --> M["화면: 목록 재조회"]
```

다이어그램 2. 저장 결과가 홈 화면에 반영되는 시점

```mermaid
sequenceDiagram
    autonumber
    actor A as 관리자
    participant P as 대시보드 화면
    participant DB as home_service_rule
    actor T as 대상 사용자
    participant L as 로그인 홈 결정
    A->>P: 저장 (3)
    P->>DB: DSBD_SEQ_U, D, R 규칙 저장
    Note over DB: 저장 즉시 DB 에는 반영되나 이미 로그인한 사용자의 홈은 바뀌지 않음
    T->>L: 다음 로그인
    L->>DB: 개인 선택, priority 높은 규칙 순으로 판정
    L-->>T: 규칙에 맞는 홈 화면
```

#### 3.7.5 변경 시 다른 화면에 미치는 영향

- 다른 화면의 데이터는 바뀌지 않으며 대상 조건에 맞는 사용자의 다음 로그인 홈만 바뀜
- `ERP_DSBD_CS`(priority 30, 부서 HS1930, HS1430)는 목록에 보이지 않지만 홈 판정에 참여함. 같은 부서 HS1430 의 `DSBD_8_D`(priority 20)보다 먼저 적용되므로 캡처의 SEQ 8 을 고쳐도 HS1430 사용자의 홈은 바뀌지 않음 ([위험 항목 10](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목))
- 현재 ERP 에는 `db_dashBoard*` 서비스가 `db_dashBoardCS` 1건뿐이라 다른 대시보드를 지정하면 `NOT_FOUND` 로 거절됨

---

### 3.8 COB03 사용자

- 화면 정의: [user-auth.js:286](../../../../../platform-hmp/core/src/main/resources/pages/role/user-auth.js#L286) (템플릿), 처리 서버: `/sys/user-auth/*`, `/sys/role-manage/user-menu-preview` (본문 [4.8](권한관리_9개프로그램_프로세스_영향분석.md#48-cob03-사용자), [부록 B](부록B_COB03-08-06_분석.md))
- 구성: 사용자 List(왼쪽 위) - 권한/역할 그룹 List(왼쪽 아래) - 메뉴권한 List(오른쪽, 읽기 전용 미리보기). 사용자 기준으로 `user_role` 을 편집함

#### 3.8.1 화면 캡처

![COB03 사용자 화면 (dev01 선택 상태)](images/COB03_main.png)

#### 3.8.2 UI 요소

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 조회 | 제목줄 버튼 | 사용자 목록을 다시 읽고 그룹·메뉴를 비움 | 항상 사용 가능 |
| 2 | 사용자 List | 그리드 | 사용자와 소속 부서 한 쌍이 1행. 열: 아이디, 사용자명, 법인코드, 법인명, 부서코드, 부서명, 유형(본사, 현장), 조회. 총 7건 | 읽기 전용. 필터 가능. 더블클릭 이벤트 있음. 그룹에 미저장 변경이 있으면 guard 확인 |
| 3 | 사용자 행 | 그리드 행 | 행 선택 시 그룹과 메뉴를 읽음. 같은 사용자의 현장 소속이 다른 행으로 나타남(csusr01 은 본사 1행, 현장 1행) | 선택(single) |
| 4 | 권한/역할 그룹 List | 그리드 | 사용자에게 부여 가능한 그룹과 부여 상태. 열: 사용, 유형, 코드, 명칭, 설명, 시작일자, 만료일자. 총 18건. 사용 중인 행은 굵은 붉은 글씨 | 사용 체크, 시작일자, 만료일자만 편집 |
| 5 | 저장 | 그리드 버튼 | 그룹 변경 행 저장 | 변경 있을 때 활성 |
| 6 | 사용 체크 | 그리드 열 | 그룹 부여 여부 | 편집(본사, 현장 유형 연동 있음) |
| 7 | 시작일자, 만료일자 | 그리드 열(날짜) | 부여 기간 | 편집 |
| 8 | 메뉴권한 List | 그리드(트리) | 사용자 실효 메뉴 미리보기(모든 조직 부여의 합집합). 열: 메뉴명, 종류, 사용(원·점 표시), 권한레벨, 부서구분, 데이터 권한, 인쇄. 제목에 사용자명 더블클릭 시 조회 안내. 총 112건 | 읽기 전용 |
| 9 | 트리 열기 버튼 | 그리드 도구 버튼 | 전체 펼치기, 전체 접기, 2레벨, 3레벨 | 항상 사용 가능 |
| 10 | 본문 미표시 영역 | 그리드 본문 | 건수는 112건이나 캡처에서 열 머리글과 행이 보이지 않음 (5절 관찰 사항 1) | - |

#### 3.8.3 조작과 이벤트

| 번호 | 조작 | 대상(캡처 번호) | 이벤트 · 핸들러 | 호출 API | 화면 반응 |
|---:|---|---|---|---|---|
| E1 | 화면 열기, 조회 클릭 | 1 | `onSearch` [user-auth.js:106](../../../../../platform-hmp/core/src/main/resources/pages/role/user-auth.js#L106) | `POST /sys/user-auth/user-list` {} | 진행 중인 그룹·메뉴 요청을 무효 처리하고 선택 키를 초기화. 그룹과 메뉴를 비운 뒤 사용자 목록 표시 |
| E2 | 사용자 행 선택 | 3 | watch `userSelection` [user-auth.js:91](../../../../../platform-hmp/core/src/main/resources/pages/role/user-auth.js#L91) → `selectUser` [user-auth.js:169](../../../../../platform-hmp/core/src/main/resources/pages/role/user-auth.js#L169) | `POST /sys/user-auth/group-list` {userId, deptId}, `POST /sys/role-manage/user-menu-preview` {userId} 병렬 | 같은 사용자·부서면 건너뜀. 본사 사용자는 현장(DY) 그룹을, 현장 사용자는 본사(DT) 그룹을 감춤. 늦게 도착한 이전 응답은 버림. 메뉴 트리는 2레벨까지 펼침 (캡처 확인: 그룹 18건, 메뉴 112건) |
| E3 | 사용자 이름 더블클릭 | 3 | `onUserDblclick` [user-auth.js:119](../../../../../platform-hmp/core/src/main/resources/pages/role/user-auth.js#L119) | E2 와 같은 두 API | 같은 사용자를 이미 읽는 중이면 건너뜀. 아니면 그룹과 메뉴를 다시 읽음 |
| E4 | 사용 체크 켜기 | 6 | `onGroupBeforeChange` [user-auth.js:131](../../../../../platform-hmp/core/src/main/resources/pages/role/user-auth.js#L131) | 없음 | 현장(DY)을 켜면 현장과 본사 그룹을 모두 끔. 본사(DT)를 켜면 현장 그룹을 끔. RULE, COMMON 부여 행은 건드리지 않음 |
| E5 | 시작일자, 만료일자 편집 | 7 | 그리드 셀 편집 | 없음 | 행에 변경 표식 |
| E6 | 저장 클릭 | 5 | `onSaveGroups` [user-auth.js:147](../../../../../platform-hmp/core/src/main/resources/pages/role/user-auth.js#L147) | `POST /sys/user-auth/group-save` {inserted, updated} (서버 레벨 2) | 사용자 미선택이면 무반응. 변경 행에 선택 사용자의 userId, companyId, deptId 를 실어 전송. 저장 후 그룹과 메뉴 재조회 |
| E7 | 트리 열기 | 9 | 그리드 트리 메뉴 | 없음 | 펼침 단계 변경 (화면 내 동작) |

#### 3.8.4 이벤트 다이어그램

다이어그램 1. 사용자 선택과 더블클릭 (E1 ~ E3)

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자
    participant P as 사용자 화면
    participant S as 서버
    U->>P: 화면 열기 (1)
    P->>S: /sys/user-auth/user-list
    S-->>P: 사용자와 부서 쌍 7건
    U->>P: 사용자 행 선택 (3)
    P->>P: guard 검사 (그룹 List 미저장 변경), 같은 사용자 부서면 종료
    par 병렬 조회
        P->>S: /sys/user-auth/group-list userId deptId
        S-->>P: 그룹 18건, 본사 사용자는 DY 숨김, 현장 사용자는 DT 숨김
    and
        P->>S: /sys/role-manage/user-menu-preview userId
        S-->>P: 실효 메뉴 트리 112건
    end
    U->>P: 사용자 이름 더블클릭
    P->>P: 같은 키 로딩 중이면 건너뜀
    P->>S: 그룹, 메뉴 다시 읽기
```

다이어그램 2. 사용 체크 연동과 저장 (E4, E6)

```mermaid
flowchart TD
    A["사용 체크 변경 (6)"] --> B{"켜는 값 Y?"}
    B -- "아니오 (끔)" --> C["연동 없음. 저장 때 해제 처리"]
    B -- "예" --> D{"켠 행의 유형"}
    D -- "현장 DY" --> E["같은 목록의 DY, DT 사용 행을 N 으로 (RULE, COMMON 제외)"]
    D -- "본사 DT" --> F["같은 목록의 DY 사용 행을 N 으로 (RULE, COMMON 제외)"]
    D -- "그 외" --> G["연동 없음"]
    C --> H["저장 클릭 (5)"]
    E --> H
    F --> H
    G --> H
    H --> I["변경 행에 userId, companyId, deptId 주입 후 group-save"]
    I --> J{"서버 판정"}
    J -- "기존 행 없음 and 사용 Y" --> K["소속 부서 검증 후 신규 부여 (org_type DEPT, ASSIGN)"]
    J -- "기존 RULE 행 해제 또는 기간 수정" --> L["USER_AUTH_RULE_READONLY 로 저장 전체 롤백"]
    J -- "ASSIGN 해제, 시작일이 미래" --> M["물리 삭제"]
    J -- "ASSIGN 해제, 그 외" --> N["종료일을 오늘로 갱신"]
    J -- "ASSIGN 시작일 변경" --> O["옛 행 삭제, 새 행 생성"]
    J -- "배타 검사 위반" --> P["현장 2개 이상 또는 본사와 현장 공존이면 저장 전체 롤백"]
    K --> Q["화면: 그룹과 메뉴 재조회"]
    M --> Q
    N --> Q
    O --> Q
```

#### 3.8.5 변경 시 다른 화면에 미치는 영향

- 같은 `user_role` 을 COB01 사용자 패널, COB06, 직무연동 엔진(RULE 행)과 공유함. COB03 저장은 COB01 사용자 패널 목록에도 반영됨
- 로그인 역할은 재로그인, 토큰 갱신, 조직 전환 후 반영됨. 해제는 종료일을 오늘로 저장하며 유효 판정이 종료일 이상이므로 당일에는 효과가 없고 다음 날부터 적용됨 ([위험 항목 9](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목))
- COB01 사용자 패널에 있는 본인 부여 금지, 시스템관리자 역할 부여 제한 가드가 COB03 저장 경로에는 없음 ([위험 항목 1](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목))
- 메뉴권한 List 는 모든 조직 부여의 합집합이므로 실제 로그인 메뉴(선택 조직 1곳 + COMMON)와 다를 수 있음

---

### 3.9 COB06 사용자(모바일)

- 화면 정의: [mobileAuthMapp.js:135](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/mobileAuthMapp.js#L135) (템플릿), 처리 서버: `/auth/getGrd_MobileUserList`, `/auth/setGrd_MobileUserCode` (본문 [4.9](권한관리_9개프로그램_프로세스_영향분석.md#49-cob06-사용자모바일), [부록 B](부록B_COB03-08-06_분석.md))
- 구성: 검색 영역(사용자, 부서) + 사용자 목록 단일 그리드. 사용자·부서별로 모바일 사용(역할 `MOBILE_USER` 부여)을 켜고 끔. 열린 시점에는 조회하지 않음

#### 3.9.1 화면 캡처

![COB06 사용자(모바일) 화면 (조회 후 7건)](images/COB06_main.png)

#### 3.9.2 UI 요소

| 번호 | 요소 | 종류 | 표시 내용 | 편집·조작 |
|---:|---|---|---|---|
| 1 | 조회 | 제목줄 버튼 | 검색 조건으로 목록을 읽음 | 항상 사용 가능 |
| 2 | 추가 | 제목줄 버튼 | 행 추가 | 캡처 시점 비활성 |
| 3 | 저장 | 제목줄 버튼 | 변경 행 저장 | 캡처 시점 비활성 |
| 4 | 사용자 검색조건 | 검색 영역(코드 선택 필드) | 사용자 코드, 이름. 선택 창(coUser)과 지우기 버튼 | 입력. 비우면 부서 조건도 함께 비워짐 |
| 5 | 부서 검색조건 | 검색 영역(코드 선택 필드) | 부서 코드, 이름. 선택 창(coDeptCd) | 입력 |
| 6 | 접기 버튼 | 검색 영역 | 검색 영역 접기와 펼치기 | 화면 내 동작 |
| 7 | 사용자 목록 | 그리드 | 열: No, 상태, 삭제, 사용자ID(필수), 사용자명, 부서코드(필수), 부서명, 사용, 비고. 총 7건 | 사용, 비고 편집. 사용자ID 는 신규 행만 선택 창으로 입력. 사용자명, 부서코드, 부서명은 읽기 전용 |
| 8 | 상태 칸 | 그리드 열 | 행 변경 표식 | - |
| 9 | 삭제 체크 | 그리드 열 | 삭제 표시 | 편집 |
| 10 | 사용 체크 | 그리드 열 | 모바일 사용 여부(`MOBILE_USER` 부여 여부) | 편집 |
| 11 | 비고 | 그리드 열 | 부여 사유(`grant_reason`, 최대 2000자) | 편집 |

#### 3.9.3 조작과 이벤트

| 번호 | 조작 | 대상(캡처 번호) | 이벤트 · 핸들러 | 호출 API | 화면 반응 |
|---:|---|---|---|---|---|
| E1 | 화면 열기 | - | `onLoad` [mobileAuthMapp.js:72](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/mobileAuthMapp.js#L72) (`searchOnLoad: false`) | 없음 | 조회하지 않아 목록 0건. `EDIT_YN=0` 이면 그리드 편집 잠금 (캡처 확인: 열린 직후 0건) |
| E2 | 조회 클릭, 검색 영역 조회 | 1 | `doSearch` [mobileAuthMapp.js:86](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/mobileAuthMapp.js#L86) → `getSheet1` [mobileAuthMapp.js:123](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/mobileAuthMapp.js#L123) | `POST /auth/getGrd_MobileUserList` {usrId, deptCd} | 미저장 변경이 있으면 확인창(WRN001). 조건 없이 조회하면 전체 사용자와 부서 쌍을 표시 (캡처 확인: 7건) |
| E3 | 사용자 검색조건 변경 | 4 | `onSearchFieldChange` [mobileAuthMapp.js:79](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/mobileAuthMapp.js#L79) | 없음 | 사용자를 비우면 부서 코드, 부서명도 비움 |
| E4 | 행 추가 | 2 | TitleBar add | 없음 | 신규 행에서만 사용자ID 선택 창이 열리며 선택 시 사용자명이 채워짐 |
| E5 | 사용 체크, 비고 편집 | 10, 11 | 그리드 셀 편집 | 없음 | 행에 변경 표식 |
| E6 | 삭제 체크 | 9 | 그리드 삭제 표시 | 없음 | 저장 시 회수(삭제) 대상이 됨 |
| E7 | 저장 클릭 | 3 | `doSave` [mobileAuthMapp.js:93](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/mobileAuthMapp.js#L93) | `POST /auth/setGrd_MobileUserCode` {inserted, updated, deleted} (서버 레벨 2) | 변경 없음이면 토스트(ALR001). 신규, 수정 행의 사용자ID, 부서코드가 비면 안내(CO_MOB_AUTH_GRID_REQUIRED, 행 번호 포함)하고 중단. 선택 행을 유지한 채 저장하고 목록 재조회 |

#### 3.9.4 이벤트 다이어그램

다이어그램 1. 조회와 저장 (E1 ~ E3, E7)

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자
    participant P as 사용자(모바일) 화면
    participant S as 서버 /auth
    U->>P: 화면 열기
    P-->>U: 목록 0건 (조회 안 함)
    U->>P: 검색조건 입력 (4, 5) 후 조회 클릭 (1)
    P->>P: 변경 있으면 확인창 WRN001
    P->>S: getGrd_MobileUserList usrId deptCd
    S-->>P: 사용자 부서 쌍 7건 (사용 Y 는 MOBILE_USER 보유)
    U->>P: 사용 체크 (10) 또는 삭제 체크 (9)
    U->>P: 저장 클릭 (3)
    P->>P: 필수 검사 (사용자ID, 부서코드)
    P->>S: setGrd_MobileUserCode inserted updated deleted
    S-->>P: 저장 결과 안내
    P->>P: 변경 표식 해제
    P->>S: getGrd_MobileUserList 재조회
```

다이어그램 2. 저장 행의 서버 해석 (E7)

```mermaid
flowchart TD
    A["저장 행"] --> B{"행 종류"}
    B -- "신규 또는 수정, 사용 Y" --> C["user_role 에 MOBILE_USER 부여: org_type DEPT, org_id 부서코드, 시작일 오늘, ASSIGN"]
    B -- "수정, 사용 N" --> D["부여 회수: 행 물리 삭제"]
    B -- "삭제 체크" --> D
    B -- "비고 변경" --> E["grant_reason 갱신"]
    C --> F["소속 부서 검증(UserOwnDeptGuard)을 거치지 않음: 목록에 없는 부서코드도 부여 가능"]
    D --> G["모바일 셸 메뉴 노출 중단 (roleGate MOBILE_USER)"]
    C --> H["모바일 셸 메뉴 노출"]
```

#### 3.9.5 변경 시 다른 화면에 미치는 영향

- 같은 `user_role` 을 COB03, COB01 사용자 패널과 공유하므로 COB03 그룹 목록의 MOBILE_USER 행, 권한 현황·변경이력 화면에 반영됨
- 모바일 셸 메뉴 목록은 설정 `UI.mobile.roleGate`(현재 `MOBILE_USER`)가 비어 있지 않을 때 현재 조직 roleIds 에 이 역할이 없으면 빈 메뉴로 응답함. roleIds 는 재로그인 후 갱신됨 ([본문 4.9](권한관리_9개프로그램_프로세스_영향분석.md#49-cob06-사용자모바일))
- 해제는 종료일이 아니라 물리 삭제이며, 삭제 권한 레벨이 설계서(3)와 달리 2 하나로 처리됨

---
## 4. 조작별 영향 대상과 반영 시점 요약

- 화면별 상세는 3절, 위험 항목과 점검 목록은 [본문 2.2](권한관리_9개프로그램_프로세스_영향분석.md#22-변경-전-반드시-알아야-할-위험-항목), [6절](권한관리_9개프로그램_프로세스_영향분석.md#6-변경-작업-전-점검-목록) 참조

| 조작 | 화면 | 바뀌는 표 | 영향받는 화면·기능 | 반영 시점 |
|---|---|---|---|---|
| 그룹 추가, 삭제, 명칭·사용 변경 | COB01, COB02 | `role` (삭제 시 `user_role`, `role_service`, `role_i18n`, `role_condition`, `role_delegation` 연쇄) | COB03 그룹 목록, COB05 그룹 선택 창, COB08 연결 대상, 권한 현황·변경이력 | 즉시 (조회 화면). 삭제는 보유자의 로그인 역할에 재로그인 후 반영 |
| 메뉴 사용, 상세권한, 복사 저장 | COB01, COB02, COB05 | `role_service` | 해당 그룹 보유자의 셸 메뉴, API 권한 판정, 조회범위, 개인정보 마스킹 | 셸 메뉴 즉시, API 판정은 stage·prod 에서 최대 600초 지연 |
| 사용자 부여, 종료일 입력 | COB01 사용자 패널, COB03 | `user_role` | 로그인 역할, 헤더 조직 Select, 메뉴 트리, 조회범위 앵커, 직무분리 검사 | 재로그인, 토큰 갱신, 조직 전환 후. 종료일 해제는 다음 날부터 |
| 모바일 사용 부여, 회수 | COB06 | `user_role` (MOBILE_USER) | 모바일 셸 메뉴 노출, COB03 그룹 목록의 해당 행 | roleIds 갱신 후(재로그인 등) |
| 직무-그룹 연결 저장 | COB08 | `role_condition`, `role.condition_join`, 저장 후 `user_role` (RULE 행) | 모든 RULE 역할 전 사용자 재평가, COB03 등록유형(자동) 표시 | 저장 직후 DB. 로그인 역할은 재로그인 후 |
| 겸직 추가, 종료, 삭제 | COA04, COB00 | `employee_dept` (이후 해당 사용자 RULE `user_role`) | 헤더 조직 Select, 로그인 기본 조직, 홈 규칙(부서 기준), COB03 사용자 목록 | 저장 직후 DB. RULE 재계산은 이벤트로 즉시(겸직 신청 승인 경로는 지연) |
| 홈 규칙 저장 | COB07 | `home_service_rule` (`DSBD_*` 규칙) | 대상 사용자의 로그인 홈 | 다음 로그인부터 |

---

## 5. 화면 확인 중 관찰한 사항과 확인하지 못한 항목

| 순번 | 구분 | 내용 | 근거와 상태 | 후속 조치 |
|---:|---|---|---|---|
| 1 | 화면 관찰 | COB03 메뉴권한 List 에 건수 112건만 표시되고 열 머리글과 행이 보이지 않음. 사용자 행 선택, 이름 더블클릭, 트리 열기의 전체 펼치기를 모두 시도했으나 같음 | 캡처와 접근성 스냅샷에서 해당 그리드의 table 이 비어 있음. 브라우저 콘솔 로그에 오류 없음. 소스는 선택 시 메뉴를 읽고 2레벨까지 펼치도록 작성되어 있어([user-auth.js:218](../../../../../platform-hmp/core/src/main/resources/pages/role/user-auth.js#L218)) 소스와 화면이 일치하지 않음. 원인(렌더링 또는 데이터)은 미확인 | 화면 담당자 확인과 브라우저 폭을 바꾼 재현 필요 |
| 2 | 소스 판독 | COB06 신규 행의 부서코드는 읽기 전용이고 사용자ID 선택 시 채워지는 칸이 사용자ID, 사용자명뿐이어서([mobileAuthMapp.js:146-148](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/mobileAuthMapp.js#L146-L148)) 신규 행에서 부서코드를 입력할 경로가 보이지 않음. 저장 검사가 부서코드를 필수로 요구하므로 추가 저장이 막힐 가능성이 있음 | 추정. 추가·저장 버튼이 캡처 시점 비활성이라 화면으로 확인하지 못했고 쓰기가 필요한 검증이라 수행하지 않음. 기존 쌍은 조회 후 사용 체크로 부여하는 경로가 가능함 | 시험 데이터로 추가 흐름 검증 필요(쓰기 작업, 승인 후 진행) |
| 3 | 화면 관찰 | COB02 사용자 패널에서 h.csadm, h.dev01 행은 법인코드, 법인명, 사용자명이 비어 있음 | 사용자 모델에서 찾지 못하는 부여 행으로 추정. [본문 9절 12번](권한관리_9개프로그램_프로세스_영향분석.md#9-확인하지-못한-항목과-후속-조치)(user_role 사용자 중 hmp_user 에 보이지 않는 사용자)와 같은 계열일 가능성이 있으나 미확인 | DB 직접 조회 필요 |
| 4 | 미수행 | 쓰기가 필요한 동작의 화면 실행(확인창 문구, 저장 후 재조회, 체크 연쇄의 화면 반응) | 읽기 전용 분석이라 수행하지 않음. 이벤트 표의 해당 동작은 소스 기준임 | 필요 시 시험 데이터와 시험 계정으로 검증. [본문 9절 4, 5, 7번](권한관리_9개프로그램_프로세스_영향분석.md#9-확인하지-못한-항목과-후속-조치) 과 같은 승인 사항 |

---

## 6. 참조

### 6.1 화면 정의 소스

| 화면 | 파일 |
|---|---|
| COB01 권한그룹 | [auth-group.js](../../../../../platform-hmp/core/src/main/resources/pages/role/auth-group.js) |
| COB02 역할그룹 | [role-group.js](../../../../../platform-hmp/core/src/main/resources/pages/role/role-group.js) |
| COB05 메뉴권한 | [menu-auth.js](../../../../../platform-hmp/core/src/main/resources/pages/role/menu-auth.js) |
| COB08 직무연동 | [job-link.js](../../../../../platform-hmp/core/src/main/resources/pages/role/job-link.js) |
| COA04 사용자겸직정보 | [deptCrent.js](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js) |
| COB00 부서별겸직정보 | [deptCriteriaCrent.js](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js) |
| COB07 대시보드 | [dashboard-auth.js](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js) |
| COB03 사용자 | [user-auth.js](../../../../../platform-hmp/core/src/main/resources/pages/role/user-auth.js) |
| COB06 사용자(모바일) | [mobileAuthMapp.js](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/mobileAuthMapp.js) |

### 6.2 캡처 이미지

| 파일 | 내용 |
|---|---|
| [COB01_main.png](images/COB01_main.png) | 권한그룹 화면 |
| [COB01_copy_dialog.png](images/COB01_copy_dialog.png) | 권한그룹 기존권한 복사 대화상자 |
| [COB02_main.png](images/COB02_main.png) | 역할그룹 화면 |
| [COB02_copy_dialog.png](images/COB02_copy_dialog.png) | 역할그룹 권한복사 대화상자 |
| [COB05_main.png](images/COB05_main.png) | 메뉴권한 화면 |
| [COB08_main.png](images/COB08_main.png) | 직무연동 화면 |
| [COA04_main.png](images/COA04_main.png) | 사용자겸직정보 화면 |
| [COB00_main.png](images/COB00_main.png) | 부서별겸직정보 화면 |
| [COB07_main.png](images/COB07_main.png) | 대시보드 화면 |
| [COB03_main.png](images/COB03_main.png) | 사용자 화면 |
| [COB06_main.png](images/COB06_main.png) | 사용자(모바일) 화면 |

- 캡처 수집 조건: 2026-12-04, ERP 개발 환경, erpadmin 로그인, 왼쪽 메뉴를 접은 1337 x 708 화면. 번호 원은 캡처 후 이미지에 덧그린 것이며 화면 요소가 아님

### 6.3 관련 문서

- [권한관리_9개프로그램_프로세스_영향분석.md](권한관리_9개프로그램_프로세스_영향분석.md): 요약, 위험 항목, 변경 영향, 점검 목록
- [부록 A](부록A_COB01-02-05_분석.md), [부록 B](부록B_COB03-08-06_분석.md), [부록 C](부록C_COB00-COA04-COB07_분석.md): 프로그램별 서버 처리 근거
