# serp 상단메뉴별 left메뉴 트리 (DOM 기준 · 펼친 트리 · 시스템관리자)

- 조회: 2026-12-07 (수집 시각 2026-12-07T08:20:51.978Z UTC) · `http://localhost:9070/index` · 화면 제목 「vPlus ERP - 휴먼플러스건축사무소」
- 방법: Aside 브라우저(`aside repl`)로 이미 로그인된 serp 탭에 붙어 상단 탭 8개를 차례로 누르고, 누를 때마다 활성 콘텐츠 `#navContents > .ib-tab-contents__item.is-active` 안의 `nav > ul` 을 재귀로 읽어 `li`·`a`·`span`·`ul` 속성을 수집했다. 화면(메뉴 항목)은 열지 않았고 저장 동작은 하지 않았다.
- 로그인 계정: 시스템관리자(사용자 확인). 화면 상단·왼쪽 패널에는 계정 표시가 없다. 메뉴는 계정 권한에 따라 달라지며 아래는 시스템관리자 기준이다.
- 「펼친 트리」: 왼쪽 메뉴는 접힌 상태여도 하위 `li` 가 DOM 에 모두 들어 있다(접힌 하위 항목은 크기 0으로 렌더링). 아래 트리는 접힘 상태와 상관없이 DOM 의 전체 단계를 펼쳐 적었다.
- 원본 DOM 수집값(항목별 `liAttrs`·`aAttrs`·`spanAttrs`·`ulAttrs`·`visible`·`depth`): 같은 폴더 `02_상단메뉴별_left메뉴트리_DOM.json`
- 트리 표기: 폴더는 `이름/  (말단 N)`, 말단은 `이름` 뒤에 `a` 의 `href` 값. 특이 속성은 줄 끝 `·` 뒤에 적었다. 특이 속성이 없는 항목의 `li`·`a`·`ul` 은 아래 1절의 기본 형태 그대로다.

## 1. DOM 구조

| 구분 | 위치·선택자 | 내용 |
|---|---|---|
| 상단 탭 | `header#header > div#headNav > div#nav-tab > div#navTab.ib-tab-tabs > div.ib-tab-tabs-item > a#navTab_tabs-{0~7}.ib-tab-tabs-item__link` | `href="javascript:void(0);"`, `title`=탭 이름, 선택 시 class 에 `is-active` 추가. 이름은 `span#navTab_tabs-{n}-title`. 같은 탭의 숨은 드롭다운 복제본 `a#navTab_tabs-{n}-dd` 가 별도로 있음 |
| 왼쪽 패널 | `aside#left-panel > div > div#navContents.ib-tab-contents` | 상단 탭 n 에 대응하는 `div#navTab_contents-{n}.ib-tab-contents__item` 8개가 처음부터 모두 들어 있고, 선택된 것만 `is-active` |
| 메뉴 뿌리 | `#navTab_contents-{n} > nav > ul` | `nav`·`ul` 속성 없음 |
| 폴더(1단계) | `li > a[href="#"] > span.menu-item-parent` + `b.collapse-sign > i.fas.fa-angle-down` | 하위 `ul` 을 가짐 |
| 폴더(2단계 이하) | `li > a[href="#"] > span` (class 없음) | 하위 `ul` 을 가짐 |
| 말단(화면) | `li > a[href="/모듈/화면ID"] > span` | `li`·`span` 속성 없음, `a` 는 `href` 만 가짐(예외는 3절) |

## 2. 요약

| 상단 탭 | 탭 a#id | 콘텐츠 div#id | 폴더 | 말단 | 최대 단계 |
|---|---|---|---:|---:|---:|
| 공통 | `navTab_tabs-0` | `navTab_contents-0` | 5 | 30 | 2 |
| 경비 | `navTab_tabs-1` | `navTab_contents-1` | 6 | 34 | 2 |
| 인사 | `navTab_tabs-2` | `navTab_contents-2` | 37 | 127 | 3 |
| 인력/영업 | `navTab_tabs-3` | `navTab_contents-3` | 4 | 11 | 2 |
| 프로젝트 | `navTab_tabs-4` | `navTab_contents-4` | 14 | 44 | 4 |
| 안전보건 | `navTab_tabs-5` | `navTab_contents-5` | 12 | 44 | 3 |
| 시스템 | `navTab_tabs-6` | `navTab_contents-6` | 6 | 26 | 2 |
| 개발참고 | `navTab_tabs-7` | `navTab_contents-7` | 14 | 54 | 3 |
| **합계** | | | **98** | **370** | |

- 말단 370 개 = 내부 경로(`/…`) 368 · 외부 링크 1 · `href="#"` 이면서 하위 없음 1
- 같은 상단 탭 안에서 말단 `href` 중복 없음

## 3. 특이 항목

| 상단 탭 | 항목 경로 | DOM | 비고 |
|---|---|---|---|
| 인사 | 복리후생 > 귀향여비 | `a href="#"`, 하위 `ul` 없음 | 화면 주소가 없는 빈 항목 |
| 개발참고 | 레이아웃 | 하위 `ul style="display: none;"` | 하위 항목 숨김 지정 |
| 개발참고 | 레이아웃 > 유형별 템플릿 | 하위 `ul style="display:none"` | 하위 항목 숨김 지정 |
| 개발참고 | 컴포넌트 > 아이콘 | `a href="https://fontawesome.com/icons?d=gallery&m=free" target="_blank"` | 외부 사이트 링크 |
| 개발참고 | 아이비시트 | 하위 `ul style="display: none;"` | 하위 항목 숨김 지정 |
| 개발참고 | 아이비시트 > 기본사용법 | 하위 `ul style="display:none"` | 하위 항목 숨김 지정 |
| 개발참고 | 덱스트업로드 | 하위 `ul style="display: none;"` | 하위 항목 숨김 지정 |
| 개발참고 | 덱스트업로드 > 기본사용법 | 하위 `ul style="display:none"` | 하위 항목 숨김 지정 |
| 개발참고 | 유틸리티 | 1단계 `li > a href="/guide/utilGuide"` | 폴더 없이 1단계에 바로 놓인 화면 |
| 개발참고 | OZ Report | 하위 `ul style="display: none;"` | 하위 항목 숨김 지정 |
| 개발참고 | OZ Report > 기본사용법 | 하위 `ul style="display:none"` | 하위 항목 숨김 지정 |

## 4. 트리

```text
상단메뉴
├── [공통]  a#navTab_tabs-0 → div#navTab_contents-0 (폴더 5 · 말단 30)
│   ├── 등록신청/  (말단 9)
│   │   ├── 휴가원작성  `/coma/cma100`
│   │   ├── 기자재신청  `/coma/cma010`
│   │   ├── 잔업신청 입력  `/coma/cma020`
│   │   ├── 제증명신청  `/coma/cma030`
│   │   ├── 학자금신청  `/coma/cma040`
│   │   ├── 유치원교육비신청  `/coma/cma050`
│   │   ├── 경조금신청  `/coma/cma060`
│   │   ├── 콘도신청  `/coma/cma080`
│   │   └── 명함신청  `/coma/cma090`
│   ├── 인사/급여/  (말단 9)
│   │   ├── 개인별 인사정보  `/comb/cmb010`
│   │   ├── 개인별 자격/경력현황  `/comb/cmb020`
│   │   ├── 급여조회  `/comb/cmb030`
│   │   ├── 개인별 근태사항 조회  `/comb/cmb040`
│   │   ├── 개인별 고과조회  `/comb/cmb050`
│   │   ├── Happy Point 조회  `/comb/cmb060`
│   │   ├── 개인별 근로/연봉계약서  `/comb/cmb070`
│   │   ├── 잔업교통비청구서  `/comb/cmb080`
│   │   └── 자녀교육비 지급현황  `/comb/cmb090`
│   ├── 프로젝트/  (말단 4)
│   │   ├── 프로젝트 현황  `/come/cme040`
│   │   ├── M/H 입력  `/come/cme010`
│   │   ├── 사고/재해보고  `/come/cme020`
│   │   └── 영업정보제보  `/come/cme050`
│   ├── 역량평가/  (말단 2)
│   │   ├── 자기평가표 작성  `/comg/cmg010`
│   │   └── 1차고과  `/comg/cmg020`
│   └── 근로관리/  (말단 6)
│       ├── 월간근로계획 작성  `/comh/cmh010`
│       ├── 평일잔업신청  `/comh/cmh020`
│       ├── 휴일잔업신청  `/comh/cmh030`
│       ├── 팀별/개인별 월근무현황  `/comh/cmh040`
│       ├── 개인별 연간근무현황  `/comh/cmh070`
│       └── 개인별 잔업실적  `/comh/cmh080`
├── [경비]  a#navTab_tabs-1 → div#navTab_contents-1 (폴더 6 · 말단 34)
│   ├── 부서경비관리/  (말단 7)
│   │   ├── 부서장별 예산편성  `/expa/expa100`
│   │   ├── 부서경비 사용내역  `/expa/expa101`
│   │   ├── 잔업교통비 전표발행  `/expa/expa130`
│   │   ├── 업무추진비 승인  `/expa/expa104`
│   │   ├── 부서장별 경비실적 조회  `/expa/expa109`
│   │   ├── 부서장별 예산/실적 조회  `/expa/expa103`
│   │   └── 카드이용내역  `/expa/expa800`
│   ├── 전도금관리/  (말단 8)
│   │   ├── 전도금 신청  `/expb/expb101`
│   │   ├── 전도금 예산편성  `/expb/expb100`
│   │   ├── 전도금 사용내역  `/expb/expb102`
│   │   ├── 시내교통비 내역  `/expb/expb103`
│   │   ├── 전도금 신청/실적 조회  `/expb/expb109`
│   │   ├── 현장항목별 년간실적  `/expb/expb108`
│   │   ├── 전체현장 실적현황 조회  `/expb/expb110`
│   │   └── 현장별 접수 승인 현황  `/expb/expb115`
│   ├── 출장관리/  (말단 7)
│   │   ├── 시내교통비 관리  `/expd/expd101`
│   │   ├── 국내출장비(신청)  `/expd/expd102`
│   │   ├── 국내출장비(정산)  `/expd/expd103`
│   │   ├── 해외출장비(신청)  `/expd/expd105`
│   │   ├── 해외출장비(정산)  `/expd/expd106`
│   │   ├── 출장비내역 조회  `/expd/expd108`
│   │   └── 유류가격 관리  `/expd/expd109`
│   ├── 일반전표관리/  (말단 1)
│   │   └── 공통 경비 배분  `/expf/expf130`
│   ├── 보증보험관리/  (말단 2)
│   │   ├── 보증보험관리  `/expg/expg101`
│   │   └── 손해배상공제  `/exph/exph101`
│   └── 주재비/  (말단 9)
│       ├── (비)주재비 심사 신청  `/expi/expi100`
│       ├── 주재비 심사신청 현황  `/expi/expi120`
│       ├── 주재비 신청(숙소/귀향여비)  `/expi/expi130`
│       ├── 비주재비 신청(출퇴근OD비)  `/expi/expi140`
│       ├── 숙소비신청 현황  `/expi/expi200`
│       ├── 귀향여비신청 현황  `/expi/expi210`
│       ├── 출퇴근OD비신청 현황  `/expi/expi220`
│       ├── (비)주재비신청 현황  `/expi/expi230`
│       └── 미신청 현황  `/expi/expi240`
├── [인사]  a#navTab_tabs-2 → div#navTab_contents-2 (폴더 37 · 말단 127)
│   ├── 인력운영/  (말단 16)
│   │   ├── 인사정보/  (말단 6)
│   │   │   ├── 전체인사정보  `/pera/pera100`
│   │   │   ├── 자격/학력현황  `/pera/pera110`
│   │   │   ├── 인사복합 검색  `/pera/pera120`
│   │   │   ├── 개인별 인사정보  `/pera/pera130Dtl`
│   │   │   ├── 부서코드 등록  `/pera/pera140`
│   │   │   └── 부서별 인사카드 출력  `/pera/pera150`
│   │   ├── 인사발령/  (말단 5)
│   │   │   ├── 인사발령 사항 입력  `/pera/pera200`
│   │   │   ├── 인사발령 현황 조회  `/pera/pera210`
│   │   │   ├── 근로계약서 확인  `/pera/pera220`
│   │   │   ├── 근로/연봉계약서 관리  `/pera/pera230`
│   │   │   └── 개인별 근로/연봉계약서  `/pera/pera240`
│   │   ├── 제증명발급/  (말단 3)
│   │   │   ├── 제증명 신청  `/pera/pera300`
│   │   │   ├── 제증명 발행  `/pera/pera310`
│   │   │   └── 제증명 발급현황 조회  `/pera/pera320`
│   │   ├── 인적자원보고서/  (말단 1)
│   │   │   └── 인적자원보고서  `/pera/pera400`
│   │   └── 회사직인등록/  (말단 1)
│   │       └── 회사직인등록  `/pera/pera900`
│   ├── 채용관리/  (말단 15)
│   │   ├── 신입사원 채용/  (말단 3)
│   │   │   ├── 채용공고  `/perb/perb100`
│   │   │   ├── 단계별 전형결과  `/perb/perb110`
│   │   │   └── 신입입사지원  `/per/contact/recruit100`
│   │   ├── 경력사원 채용/  (말단 4)
│   │   │   ├── 채용공고  `/perb/perb200`
│   │   │   ├── 단계별 전형결과  `/perb/perb210`
│   │   │   ├── 직급/연봉 협의서  `/perb/perb230`
│   │   │   └── 경력입사지원  `/per/contact/recruit200`
│   │   ├── 실습생 채용/  (말단 3)
│   │   │   ├── 채용공고  `/perb/perb300`
│   │   │   ├── 단계별 전형결과  `/perb/perb310`
│   │   │   └── 실습생입사지원  `/per/contact/recruit300`
│   │   └── 면접관리/  (말단 5)
│   │       ├── 면접대장  `/perb/perb400`
│   │       ├── 면접계획  `/perb/perb410`
│   │       ├── 면접평가  `/perb/perb420`
│   │       ├── 면접기록  `/perb/perb430`
│   │       └── 면접결과  `/perb/perb440`
│   ├── 복무관리/  (말단 23)
│   │   ├── 근태관리/  (말단 6)
│   │   │   ├── 휴가원작성  `/perc/perc100`
│   │   │   ├── 계약직 근무일수 산정  `/perc/perc110`
│   │   │   ├── 년차사용촉진 안내 출력  `/perc/perc120`
│   │   │   ├── 년차사용촉진(계획일)  `/perc/perc130`
│   │   │   ├── 근태사항 입력  `/perc/perc140`
│   │   │   └── 개인별 근태사항 조회  `/perc/perc150`
│   │   ├── 잔업관리/  (말단 6)
│   │   │   ├── 잔업비 기준 등록  `/perc/perc200`
│   │   │   ├── 잔업신청 입력  `/perc/perc210`
│   │   │   ├── 전체 잔,특근 집계표  `/perc/perc230`
│   │   │   ├── 잔업교통비 청구서  `/perc/perc240`
│   │   │   ├── 부서별 잔,특근 실적집계  `/perc/perc250`
│   │   │   └── 개인별 잔업실적  `/perc/perc260`
│   │   ├── 출근관리/  (말단 3)
│   │   │   ├── 출근등록  `/perc/perc300`
│   │   │   ├── 출근현황조회  `/perc/perc310`
│   │   │   └── 출근등록 예외자관리  `/perc/perc320`
│   │   ├── 휴일관리/  (말단 1)
│   │   │   └── 휴일등록  `/perc/perc400`
│   │   └── 근로관리/  (말단 7)
│   │       ├── 월간근로계획 작성  `/perc/perc500`
│   │       ├── 평일잔업신청  `/perc/perc510`
│   │       ├── 휴일잔업신청  `/perc/perc520`
│   │       ├── 팀별/개인별 월근무현황  `/perc/perc530`
│   │       ├── 일별/개인별 근무계획  `/perc/perc540`
│   │       ├── 부서별 연간근무현황  `/perc/perc550`
│   │       └── 개인별 연간근무현황  `/perc/perc560`
│   ├── 평가관리/  (말단 28)
│   │   ├── 업적고과/  (말단 13)
│   │   │   ├── 고과일정 관리  `/perd/perd100`
│   │   │   ├── 고과대상자 관리  `/perd/perd110`
│   │   │   ├── 이전현장 고과대상자 관리  `/perd/perd111`
│   │   │   ├── 고과 진행현황  `/perd/perd120`
│   │   │   ├── 조직평가 등록  `/perd/perd130`
│   │   │   ├── 자기 평가표 작성  `/perd/perd140`
│   │   │   ├── 1차고과  `/perd/perd150`
│   │   │   ├── 2차고과  `/perd/perd160`
│   │   │   ├── 단장평가  `/perd/perd170`
│   │   │   ├── 고과조정  `/perd/perd180`
│   │   │   ├── 이전현장평가  `/perd/perd190`
│   │   │   ├── 조직평가 반영결과  `/perd/perd1a0`
│   │   │   └── 고과확정  `/perd/perd1b0`
│   │   ├── 승격/  (말단 4)
│   │   │   ├── 개인별 인정점수 입력  `/perd/perd200`
│   │   │   ├── 고과 기준정보 입력  `/perd/perd210`
│   │   │   ├── 승격기준점수 입력  `/perd/perd220`
│   │   │   └── 승격사정조서 입력  `/perd/perd230`
│   │   ├── 고과현황/  (말단 2)
│   │   │   ├── 개인별 고과조회  `/perd/perd300`
│   │   │   └── 고과취득현황  `/perd/perd310`
│   │   └── 역량고과/  (말단 9)
│   │       ├── 고과일정 관리  `/perd/perd400`
│   │       ├── 고과대상자 관리  `/perd/perd410`
│   │       ├── 역량고과 진행현황  `/perd/perd420`
│   │       ├── 자기 평가표작성  `/perd/perd430`
│   │       ├── 1차고과  `/perd/perd440`
│   │       ├── 2차고과  `/perd/perd450`
│   │       ├── 단장평가  `/perd/perd460`
│   │       ├── 고과조정  `/perd/perd470`
│   │       └── 고과확정  `/perd/perd480`
│   ├── 급여관리/  (말단 7)
│   │   ├── 월급여관리/  (말단 1)
│   │   │   └── 급여작업 결과 일괄 등록  `/paya/paya300`
│   │   ├── 지급액관리/  (말단 3)
│   │   │   ├── 급여지급내역조회  `/payb/payb100`
│   │   │   ├── 연간급여내역조회  `/payb/payb200`
│   │   │   └── 급여조서출력(지급대장)  `/payb/payb300`
│   │   └── 급여현황/  (말단 3)
│   │       ├── 급여관리(BSH)  `/payd/payd100`
│   │       ├── 급여내역사용관리  `/payc/payc100`
│   │       └── 급여조회  `/payc/payc200`
│   ├── 복리후생/  (말단 32)
│   │   ├── 자녀학자금/  (말단 4)
│   │   │   ├── 학자금 신청 입력  `/gama/gama100`
│   │   │   ├── 학자금 신청 접수/승인  `/gama/gama200`
│   │   │   ├── 학자금 현황  `/gama/gama300`
│   │   │   └── 자녀교육비 지급현황  `/gama/gama400`
│   │   ├── 유치원교육비/  (말단 3)
│   │   │   ├── 유치원교육비 신청 입력  `/gamb/gamb100`
│   │   │   ├── 유치원교육비 접수/승인  `/gamb/gamb200`
│   │   │   └── 유치원교육비 현황  `/gamb/gamb300`
│   │   ├── 중식식권/  (말단 3)
│   │   │   ├── 중식식권 신청 입력  `/gamc/gamc100`
│   │   │   ├── 중식식권 추가신청  `/gamc/gamc200`
│   │   │   └── 중식식권 발행현황  `/gamc/gamc300`
│   │   ├── 경조금/  (말단 4)
│   │   │   ├── 경조금 지급기준 등록  `/gamd/gamd100`
│   │   │   ├── 경조금 신청 입력  `/gamd/gamd200`
│   │   │   ├── 경조금 접수/승인  `/gamd/gamd300`
│   │   │   └── 경조금 지급현황  `/gamd/gamd400`
│   │   ├── 법인콘도/  (말단 4)
│   │   │   ├── 콘도 등록  `/game/game100`
│   │   │   ├── 콘도 신청 입력  `/game/game200`
│   │   │   ├── 콘도 신청 접수/승인  `/game/game300`
│   │   │   └── 콘도 총괄현황  `/game/game400`
│   │   ├── 귀향여비  `#`  · href=`#` · 하위 li 없음
│   │   ├── HAPPY ZONE/  (말단 5)
│   │   │   ├── Happy Point 조회  `/gamh/gamh100`
│   │   │   ├── Point 신청승인(사용내역)  `/gamh/gamh200`
│   │   │   ├── Point 등록  `/gamh/gamh400`
│   │   │   ├── 부서별 신청내역  `/gamh/gamh600`
│   │   │   └── Happy Point 추가등록  `/gamh/gamh700`
│   │   ├── 명함관리/  (말단 2)
│   │   │   ├── 명함신청  `/gamn/gamn100`
│   │   │   └── 명함신청 현황  `/gamn/gamn200`
│   │   ├── 대외공문관리/  (말단 4)
│   │   │   ├── 대외공문 발송  `/gami/gami100`
│   │   │   ├── 대외공문 발송대장  `/gami/gami110`
│   │   │   ├── 대외공문 접수  `/gami/gami200`
│   │   │   └── 대외공문 접수대장  `/gami/gami210`
│   │   └── 우편물관리/  (말단 2)
│   │       ├── 우편물 접수  `/gami/gami300`
│   │       └── 우편물 수령  `/gami/gami400`
│   └── 교육관리/  (말단 6)
│       ├── 교육과정 등록  `/pere/pere100`
│       ├── 교육훈련  `/pere/pere200`
│       ├── 교육신청 승인  `/pere/pere300`
│       ├── 교육대상자 등록  `/pere/pere400`
│       ├── 교육이수결과 입력  `/pere/pere500`
│       └── 교육현황 조회  `/pere/pere600`
├── [인력/영업]  a#navTab_tabs-3 → div#navTab_contents-3 (폴더 4 · 말단 11)
│   ├── 인력운영/  (말단 4)
│   │   ├── 경력기반인력관리  `/prjm/prjm100`
│   │   ├── 자격기반인력관리  `/prjm/prjm200`
│   │   ├── 개인별 자격/경력현황  `/prjm/prjm300`
│   │   └── 기술인현황조회  `/prjm/prjm400`
│   ├── 인력관리/  (말단 4)
│   │   ├── 프로젝트 관리  `/prjl/prjl100`
│   │   ├── 인력배치현황(데이터)  `/prjl/prjl200`
│   │   ├── 인력배치현황(그래프)  `/prjl/prjl400`
│   │   └── 기술인활용도  `/prjl/prjl350`
│   ├── 영업정보/  (말단 2)
│   │   ├── 영업정보제보  `/eisc/eisc100`
│   │   └── 수주사전심사  `/eisc/eisc200`
│   └── 실적관리/  (말단 1)
│       └── 회사실적 조회  `/eisd/eisd100`
├── [프로젝트]  a#navTab_tabs-4 → div#navTab_contents-4 (폴더 14 · 말단 44)
│   ├── 프로젝트 등록 관리/  (말단 1)
│   │   └── 프로젝트 현황  `/prja/prja100`
│   ├── 실행관리/  (말단 12)
│   │   ├── 실행계획/  (말단 4)
│   │   │   ├── 실행 Simulation  `/cmsa/cmsa100`
│   │   │   ├── 실행계획등록  `/cmsa/cmsa200`
│   │   │   ├── 실행 인력관리  `/cmsa/cmsa250`
│   │   │   └── 등급별용역비관리  `/cmsa/cmsa300`
│   │   ├── 실행분석/  (말단 7)
│   │   │   ├── M/H 미입력자 현황  `/cmsb/cmsb100`
│   │   │   ├── M/H 입력 현황  `/cmsb/cmsb200`
│   │   │   ├── M/H 미승인 현황  `/cmsb/cmsb300`
│   │   │   ├── 실행 미계획 현황  `/cmsb/cmsb400`
│   │   │   ├── 실행 미정산 현황  `/cmsb/cmsb500`
│   │   │   ├── 실행 계획 현황  `/cmsb/cmsb600`
│   │   │   └── 실행 정산 현황  `/cmsb/cmsb700`
│   │   └── 실행정산/  (말단 1)
│   │       └── 실행정산 출력  `/cmsc/cmsc100rep`
│   ├── M/H 관리/  (말단 9)
│   │   ├── 실행 M/H 등록  `/prjc/prjc100`
│   │   ├── PM별 실행 M/H 승인  `/prjc/prjc200`
│   │   ├── 합사인원관리  `/prjc/prjc400`
│   │   ├── 개인별 투입 M/H 현황  `/prjc/prjc600`
│   │   ├── 개인별 미승인 M/H 현황  `/prjc/prjc700`
│   │   ├── 부서별 미승인M/H현황  `/prjc/prjc800`
│   │   ├── PM별 미승인 M/H현황  `/prjc/prjc810`
│   │   ├── 프로젝트별 투입 M/H 현황  `/prjc/prjc900`
│   │   └── 잔업입력  `/prjc/prjc500`
│   ├── 계약/매출관리/  (말단 5)
│   │   ├── 계약 현황  `/eisa/eisa100`
│   │   ├── 매출관리 실적  `/eisa/eisa600`
│   │   ├── 수주/매출/외주 현황  `/eisa/eisa200`
│   │   ├── 매출현황  `/eisa/eisa300`
│   │   └── 수주/매출 외주관리  `/eisa/eisa500`
│   ├── 외주관리/  (말단 4)
│   │   └── 외주계약/  (말단 4)
│   │       ├── 외주품의  `/prje/prje800`
│   │       ├── 계약진행현황  `/prje/prje600`
│   │       ├── 계약기성현황  `/prje/prje900`
│   │       └── 외주실적현황  `/prje/prje200`
│   ├── 협력회사/  (말단 11)
│   │   ├── 협력회사신청관리  `/prjf/prjf735`
│   │   ├── 협력회사관리  `/prjf/prjf730`
│   │   ├── 정보변경기간설정  `/prjf/prjf710`
│   │   ├── 협력회사평가/  (말단 4)
│   │   │   ├── 평가대상  `/prjf/prjf810`
│   │   │   ├── 1차평가  `/prjf/prjf811`
│   │   │   ├── 2차평가  `/prjf/prjf812`
│   │   │   └── 안전평가  `/prjf/prjf813`
│   │   └── 고객센터/  (말단 4)
│   │       └── 게시판/  (말단 4)
│   │           ├── 공지사항  `/prjf/prjf500`
│   │           ├── FAQ  `/prjf/prjf510`
│   │           ├── 묻고답하기  `/prjf/prjf520`
│   │           └── 자료실  `/prjf/prjf530`
│   └── 발주처관리/  (말단 2)
│       ├── 발주처 등록  `/prjb/prjb100`
│       └── 프로젝트 참여 정보  `/prjb/prjb200`
├── [안전보건]  a#navTab_tabs-5 → div#navTab_contents-5 (폴더 12 · 말단 44)
│   ├── 일일 위험작업/  (말단 2)
│   │   ├── 일일 위험작업 등록  `/qsea/qsea100`
│   │   └── 일일 위험작업 현황  `/qsea/qsea200`
│   ├── 중대재해처벌법/  (말단 12)
│   │   ├── 현장안전보건방침  `/qseb/qseb100`
│   │   ├── 안전활동추진계획  `/qseb/qseb110`
│   │   ├── 안전활동추진실적  `/qseb/qseb120`
│   │   ├── 본사 안전교육일지  `/qseb/qseb200`
│   │   ├── 현장 안전교육일지  `/qseb/qseb300`
│   │   ├── 자체위험성평가/  (말단 6)
│   │   │   ├── 자체위험성평가 기준작성  `/qseb/qseb400`
│   │   │   ├── 위험성평가 기준 작성  `/qseb/qseb410`
│   │   │   ├── 위험성평가표 작성  `/qseb/qseb420`
│   │   │   ├── 위험성등록부  `/qseb/qseb430`
│   │   │   ├── 감소대책 및 실행계획  `/qseb/qseb440`
│   │   │   └── 감소대책 및 이행실적  `/qseb/qseb450`
│   │   └── 비상사태대응훈련  `/qseb/qseb480`
│   ├── 공사현황/  (말단 9)
│   │   ├── 공사개요  `/qsec/qsec100`
│   │   ├── 협력회사 등록  `/qsec/qsec110`
│   │   ├── 현장별 리스크 평가서  `/qsec/qsec120`
│   │   ├── 현장별 리스크 평가서(본사용)  `/qsec/qsec121`
│   │   ├── 순회점검일지  `/qsec/qsec130`
│   │   ├── 주간업무보고  `/qsec/qsec140`
│   │   ├── 위험작업파일 관리  `/qsec/qsec141`
│   │   ├── 주간업무보고(본사)  `/qsec/qsec142`
│   │   └── 월간감리보고서  `/qsec/qsec150`
│   ├── 안전관리/  (말단 9)
│   │   ├── 안전관리계획서  `/qsed/qsed100`
│   │   ├── 정기안전점검  `/qsed/qsed200`
│   │   ├── 시정지시서(안전)  `/qsed/qsed300`
│   │   ├── 사고/재해보고/  (말단 2)
│   │   │   ├── 종사자사고(협력사포함)  `/qsed/qsed400`
│   │   │   └── 현장관련사고  `/qsed/qsed410`
│   │   ├── 사고보고서/  (말단 2)
│   │   │   ├── 종사자사고(협력사포함)  `/qsed/qsed500`
│   │   │   └── 현장관련사고  `/qsed/qsed510`
│   │   └── 외부기관점검보고/  (말단 2)
│   │       ├── 외부기관점검지적사항  `/qsed/qsed600`
│   │       └── 외부기관점검조치결과  `/qsed/qsed610`
│   ├── 품질관리/  (말단 3)
│   │   ├── 품질관리(시험)계획서  `/qsee/qsee100`
│   │   ├── 품질시험.검사실적보고서  `/qsee/qsee200`
│   │   └── 시정지시서(품질)  `/qsee/qsee300`
│   ├── 안전평가관리/  (말단 1)
│   │   └── 안전관리 등록현황(본사)  `/qsee/qsee950`
│   ├── 안전용품관리/  (말단 6)
│   │   ├── 안전용품 입고  `/qsee/qsee400`
│   │   ├── 안전용품 신청  `/qsee/qsee500`
│   │   ├── 안전용품 마감 및 집계  `/qsee/qsee600`
│   │   ├── 안전용품 출고  `/qsee/qsee750`
│   │   ├── 안전용품 지급현황  `/qsee/qsee700`
│   │   └── 안전용품 재고현황  `/qsee/qsee710`
│   └── 본사문서접수함/  (말단 2)
│       ├── 본사 문서 접수/등록  `/qsef/qsef100`
│       └── 현장 문서 접수/등록  `/qsef/qsef200`
├── [시스템]  a#navTab_tabs-6 → div#navTab_contents-6 (폴더 6 · 말단 26)
│   ├── 기자재관리/  (말단 2)
│   │   ├── 대여일정  `/equa/equa100`
│   │   └── 장비관리  `/equa/equa120`
│   ├── 기초정보관리/  (말단 7)
│   │   ├── 시스템공통코드  `/ccd/comCodeMng`
│   │   ├── 인사공통코드  `/ccd/perComCodeMng`
│   │   ├── 프로젝트공통코드  `/ccd/prjComCodeMng`
│   │   ├── epass공통코드  `/ccd/epassComCodeMng`
│   │   ├── 회사조직도  `/ccd/deptComCodeMng`
│   │   ├── 사용자정보  `/usr/usrMng`
│   │   └── 거래처코드  `/ccd/tradeCode`
│   ├── 권한관리/  (말단 6)
│   │   ├── 겸직정보  `/usr/deptCrent`
│   │   ├── 권한그룹  `/auth/authGrp`
│   │   ├── 역할그룹  `/auth/roleGrp`
│   │   ├── 메뉴권한  `/auth/authMnu`
│   │   ├── 사용자권한  `/auth/authMapp`
│   │   └── 대시보드권한관리  `/auth/dashbrdAuth`
│   ├── 권한이력/  (말단 6)
│   │   ├── (권한현황) 권한그룹-메뉴  `/auth/authGrpInfo`
│   │   ├── (권한현황) 권한그룹-사용자  `/auth/authUsrInfo`
│   │   ├── (권한현황) 사용자-권한그룹  `/auth/usrAuthInfo`
│   │   ├── (변경이력) 사용자  `/auth/chgAuthUsrInfo`
│   │   ├── (변경이력) 권한그룹  `/auth/chgAuthGrpInfo`
│   │   └── (접속이력) 개인정보  `/auth/privCnct`
│   ├── 시스템관리/  (말단 4)
│   │   ├── 메뉴정보  `/mnu/mnuMng`
│   │   ├── 도움말  `/mnu/mnuHelpMng`
│   │   ├── 결재진행로그  `/aproval/aprvLog`
│   │   └── 에러로그  `/err/errorLog`
│   └── 샘플/  (말단 1)
│       └── 샘플리스트1  `/guide/sampleGuide`
└── [개발참고]  a#navTab_tabs-7 → div#navTab_contents-7 (폴더 14 · 말단 54)
    ├── 개발 공지사항/  (말단 2)
    │   ├── 공지사항  `/guide/brd/notice`
    │   └── 자료실  `/guide/brd/refer`
    ├── 개발 표준정의/  (말단 1)
    │   └── 개발표준정의  `/resources/guide/vPlusGuide.0.9.2.pdf`
    ├── 레이아웃/  (말단 13)  · 하위 ul style=`display: none;`
    │   ├── 기본 레이아웃  `/guide/layoutMain`
    │   ├── 기본 레이아웃 생성  `/guide/layoutGen`
    │   └── 유형별 템플릿/  (말단 11)  · 하위 ul style=`display:none`
    │       ├── 싱글 그리드  `/guide/singleGrid`
    │       ├── 멀티그리드(좌/우)  `/guide/multiGrid_LR`
    │       ├── 멀티그리드(좌2/우)  `/guide/multiGrid_L2R`
    │       ├── 멀티그리드(좌/우2)  `/guide/multiGrid_LR2`
    │       ├── 멀티그리드(상/하)  `/guide/multiGrid_TB`
    │       ├── 폼&그리드(좌/우)  `/guide/formGrid_LR`
    │       ├── 싱글 폼  `/guide/singleForm`
    │       ├── 싱글 탭  `/guide/singleTab`
    │       ├── 그리드&탭(상/하)  `/guide/gridTab_TB`
    │       ├── Split 그리드(좌/우)  `/guide/splitGrid_LR`
    │       └── Split 그리드(상/하)  `/guide/multiSplitGrid`
    ├── 컴포넌트/  (말단 8)
    │   ├── UI : 폼  `/guide/formUI`
    │   ├── UI : 버튼  `/guide/buttonUI`
    │   ├── UI : 탭&팝업&메세지  `/guide/popupUI`
    │   ├── UI : 코드연동  `/guide/comcodeUI`
    │   ├── UI : 코드파인드  `/guide/deptfindUI`
    │   ├── UI : 기타  `/guide/etcUI`
    │   ├── UI : Validation  `/guide/validationUI`
    │   └── 아이콘  `https://fontawesome.com/icons?d=gallery&m=free`  · target=`_blank`(외부 링크)
    ├── 아이비시트/  (말단 10)  · 하위 ul style=`display: none;`
    │   ├── 기본매뉴얼  `/resources/guide/IBSheetGuide_V7.0.13.pdf`
    │   ├── 페이징매뉴얼  `/resources/guide/IBShee7ServerPagingGuide.pdf`
    │   └── 기본사용법/  (말단 8)  · 하위 ul style=`display:none`
    │       ├── FORM  `/guide/ibForm`
    │       ├── MULTI  `/guide/ibMltSearch`
    │       ├── DATA-CHAINING  `/guide/ibDataChain`
    │       ├── EXCEL  `/guide/ibExcel`
    │       ├── EXCEL-DRM-IMPORT  `/guide/ibXlsDrm`
    │       ├── 차트  `/guide/ibChart`
    │       ├── 기타  `/guide/ibEtc`
    │       └── 블럭  `/guide/ibBlocked`
    ├── 덱스트업로드/  (말단 5)  · 하위 ul style=`display: none;`
    │   ├── 매뉴얼  `/guide/dextGuide`
    │   └── 기본사용법/  (말단 4)  · 하위 ul style=`display:none`
    │       ├── 폼  `/guide/dextForm`
    │       ├── 사진  `/guide/dextPict`
    │       ├── 사진-설명  `/guide/dextPictDscb`
    │       └── 그리드  `/guide/dextGrid`
    ├── 더존ERP10/  (말단 3)
    │   ├── API실행  `/guide/dzErp10ApiExec`
    │   ├── API관리  `/guide/dzErp10ApiMngm`
    │   └── API LOG조회  `/guide/dzErp10ApiLog`
    ├── NICE/  (말단 1)
    │   └── 안심본인인증  `/guide/certMan`
    ├── 삼우씨엠/  (말단 3)
    │   ├── 암호화  `/guide/encrypt`
    │   ├── 메세지 전송  `/guide/sendMsg`
    │   └── 이메일 전송  `/guide/sendEmail`
    ├── 유틸리티  `/guide/utilGuide`
    └── OZ Report/  (말단 7)  · 하위 ul style=`display: none;`
        ├── 작성가이드  `/resources/guide/Report_guide_v1.0.pdf`
        ├── 개발환경설정참고  `/resources/guide/ozReport_DevConfig.pdf`
        └── 기본사용법/  (말단 5)  · 하위 ul style=`display:none`
            ├── 리포트 호출방법  `/guide/ozReport`
            ├── 리포트 조회화면  `/guide/ozReportSearch`
            ├── 멀티리포트  `/guide/ozReportMulti`
            ├── 사진리포트  `/guide/ozReportPicts`
            └── 리포트PDF-메일  `/guide/ozReportExport`
```
