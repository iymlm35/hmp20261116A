# serp JSP 와 오즈리포트(ozr) 관계 요약

- 기준: `hmp202061207A-serp\plc\src\main` 의 JSP·JS 와 `WEB-INF/oz/report/samoocm_serp` 의 ozr 366개를 문자열 검색으로 대조했다. 조회: 2026-12-08.
- 대상·제외 대상: [serp메뉴트리.md](serp메뉴트리.md) 의 구분을 따른다. 제외 대상은 개발참고 탭 전체와 시스템 탭의 샘플이다. 그 메뉴에 연결된 JSP 와 그 JSP 의 ozr 이 제외 대상이고, 나머지는 대상이다.
- JSP–메뉴 연결: 메뉴 정보 화면(메뉴 URL 과 PATH 를 가진 화면)의 데이터는 저장소에 없다. 그래서 메뉴 URL 의 화면 ID 와 JSP 폴더·파일명이 같은 것을 연결로 보았다. 공통 탭처럼 메뉴 URL 과 JSP 이름이 다른 메뉴(예: `/coma/cma100` → PATH `/per/perc/perc100`)는 이름으로 연결되지 않는다.
- 한계: 경로를 변수·DB 값으로 조합하는 호출은 같은 파일 안의 문자열로 후보를 추정했다(표에서 「후보」·「패턴」). 호출이 확인되지 않은 ozr 이 실제로 안 쓰인다는 뜻은 아니다.

## 1. 호출 구조

| 단계 | 구성요소 | 내용 | 위치 |
|---|---|---|---|
| 1 | JSP·JS | `rptName`(ozr 경로)·`odiName`·`odiArgs`·`formArgs` 를 만들어 공통 함수 호출. 경로는 JSP 안에 문자열로 직접 들어 있음 | `WEB-INF/jsp/**`, `resources/js/module/per.lib.js` |
| 2 | 공통 JS 함수 | `gfnOpenFormOzWindow`(화면 안 iframe `ozFormView`) · `gfnOpenOzWindow`(팝업) · `gfnOpenLayerOzWindow`(레이어). 일부는 모듈 공통 함수 `prjfnSetPrint`·`perfnSetPrint`·`perfnSetRptGoga` 경유 | `resources/js/app.util.min.js`, `resources/js/module/prj.lib.js`, `per.lib.js` |
| 3 | 컨트롤러 | POST `/ozViewer` → `rptName`·`odiName`·`odiArgs`·사용자 정보를 암호화해 뷰에 전달 | `MainController.java` `page_Ozviewer` |
| 4 | 뷰 | 암호화된 값으로 OZ 뷰어 실행 | `WEB-INF/jsp/include/ozviewer.jsp` |
| 5 | OZ 서버 | `spring.ozcfg.urldPath` 의 OZ 서버가 ozr 을 읽어 렌더링 | `application.yml` (`http://192.168.1.23:3030/oz90/`) |

## 2. 수치 요약

| 구분 | 호출 파일 | ozr 파일 | 호출 확정 | 호출 후보(동적 조합 추정) | 호출 미확인 |
|---|---:|---:|---:|---:|---:|
| 대상 | 79 | 359 | 210 | 108 | 41 |
| 제외 | 4 | 7 | 5 | 0 | 2 |
| **합계** | **83** | **366** | **215** | **108** | **43** |

- 호출 파일 83개는 JSP 82개와 JS 1개(`per.lib.js`)다. 대상 79개 중 메뉴 URL 과 이름이 맞는 것 50개, 상위 화면(상세·팝업)이 연결된 것 11개, 연결 메뉴 미확인 17개, 공통 JS 1개다.
- 호출 확정: 경로가 JSP·JS 에 문자열로 있거나, 같은 파일의 대입문으로 값이 정해지는 것. 호출 후보: `pera230`·`pera240` 의 `pinb5xx` + 코드값 조합처럼 값이 DB 에서 정해져 실제 호출 여부를 알 수 없는 것(6-1).
- ozr 의 구분은 호출하는 JSP 기준이며, `co/guide` 폴더의 ozr 은 제외 대상으로 보았다.

## 3. 대상

### 3-1. 모듈별 요약

| 모듈(JSP 폴더) | 호출 파일 수 | 메뉴 연결 | 상위 화면 연결 | 메뉴 미확인 | 호출이 확인된 ozr 수 |
|---|---:|---:|---:|---:|---:|
| per | 26 | 22 | 2 | 2 | 208 |
| exp | 16 | 10 | 1 | 5 | 26 |
| prj | 13 | 1 | 4 | 8 | 31 |
| qse | 9 | 7 | 2 | 0 | 9 |
| gam | 6 | 4 | 0 | 2 | 8 |
| cms | 3 | 2 | 1 | 0 | 6 |
| pay | 3 | 3 | 0 | 0 | 21 |
| eis | 2 | 1 | 1 | 0 | 3 |
| js (`per.lib.js`) | 1 | 0 | 0 | 0 | 7 |

- 모듈 JSP 폴더와 ozr 폴더는 일대일이 아니다. `qse`·`cms` JSP 는 ozr 폴더 `prj` 아래 파일을 호출한다. 호출이 확인된 ozr 수에는 후보가 포함된다.

### 3-2. JSP(JS)별 호출 ozr

ozr 경로는 `samoocm_serp` 아래 상대 경로다. 취소선은 파일이 없는 경로다. 「ozr 수」는 확인된 것과 후보를 합한 수다. 연결 메뉴는 `상단 탭 > 폴더 > 메뉴 (URL)` 이며 3개까지만 적었다.

#### per

| JSP(JS) | 연결 메뉴 | ozr 수 | 호출 ozr | 비고 |
|---|---|---:|---|---|
| `per/pera/pera100Dtl.jsp` | (상위 화면) 인사 > 인력운영 > 인사정보 > 전체인사정보 (`/pera/pera100`) | 3 | `per/ins/insa210.ozr`<br>`per/ins/insb210.ozr`<br>`per/pin/pina100.ozr` |  |
| `per/pera/pera150.jsp` | 인사 > 인력운영 > 인사정보 > 부서별 인사카드 출력 (`/pera/pera150`) | 4 | `per/pin/pina200_0_design.ozr`<br>`per/pin/pina200_1_design.ozr`<br>`per/pin/pina200_2_design.ozr`<br>`per/pin/pina200_3_design.ozr` |  |
| `per/pera/pera220.jsp` | 인사 > 인력운영 > 인사발령 > 근로계약서 확인 (`/pera/pera220`) | 3 | `per/pin/pinb300_design.ozr`<br>`per/pin/pinb301_design.ozr`<br>`per/pin/pinb302_design.ozr` |  |
| `per/pera/pera230.jsp` | 인사 > 인력운영 > 인사발령 > 근로/연봉계약서 관리 (`/pera/pera230`) | 148 | `per/pin/pinb500A_design.ozr`<br>`per/pin/pinb500B_design.ozr`<br>`per/pin/pinb500P1_design.ozr`<br>`per/pin/pinb500P2_design.ozr`<br>`per/pin/pinb500TA_design.ozr`<br>`per/pin/pinb500TB_design.ozr`<br>`per/pin/pinb500TC_design.ozr`<br>`per/pin/pinb500TD_design.ozr`<br>`per/pin/pinb501A_design.ozr`<br>`per/pin/pinb501B_design.ozr`<br>`per/pin/pinb501P1_design.ozr`<br>`per/pin/pinb501P2_design.ozr`<br>`per/pin/pinb501TA_design.ozr`<br>`per/pin/pinb501TB_design.ozr`<br>`per/pin/pinb501TC_design.ozr`<br>`per/pin/pinb501TD_design.ozr`<br>`per/pin/pinb501_design.ozr`<br>`per/pin/pinb502A_design.ozr`<br>`per/pin/pinb502B_design.ozr`<br>`per/pin/pinb502P1_design.ozr`<br>`per/pin/pinb502P2_design.ozr`<br>`per/pin/pinb502TA_design.ozr`<br>`per/pin/pinb502TB_design.ozr`<br>`per/pin/pinb502TC_design.ozr`<br>`per/pin/pinb502TD_design.ozr`<br>`per/pin/pinb502_design.ozr`<br>`per/pin/pinb503A_design.ozr`<br>`per/pin/pinb503B_design.ozr`<br>`per/pin/pinb503P1_design.ozr`<br>`per/pin/pinb503P2_design.ozr`<br>`per/pin/pinb503TA_design.ozr`<br>`per/pin/pinb503TB_design.ozr`<br>`per/pin/pinb503TC_design.ozr`<br>`per/pin/pinb503TD_design.ozr`<br>`per/pin/pinb503_design.ozr`<br>`per/pin/pinb504_design.ozr`<br>`per/pin/pinb505_design.ozr`<br>`per/pin/pinb506_design.ozr`<br>`per/pin/pinb507_design.ozr`<br>`per/pin/pinb508_design.ozr`<br>`per/pin/pinb5xx{bnsgbn}_design.ozr` (패턴 · 후보 108개) | 경로 일부를 변수로 조합 |
| `per/pera/pera240.jsp` | 인사 > 인력운영 > 인사발령 > 개인별 근로/연봉계약서 (`/pera/pera240`) | 148 | `per/pin/pinb500A_design.ozr`<br>`per/pin/pinb500B_design.ozr`<br>`per/pin/pinb500P1_design.ozr`<br>`per/pin/pinb500P2_design.ozr`<br>`per/pin/pinb500TA_design.ozr`<br>`per/pin/pinb500TB_design.ozr`<br>`per/pin/pinb500TC_design.ozr`<br>`per/pin/pinb500TD_design.ozr`<br>`per/pin/pinb501A_design.ozr`<br>`per/pin/pinb501B_design.ozr`<br>`per/pin/pinb501P1_design.ozr`<br>`per/pin/pinb501P2_design.ozr`<br>`per/pin/pinb501TA_design.ozr`<br>`per/pin/pinb501TB_design.ozr`<br>`per/pin/pinb501TC_design.ozr`<br>`per/pin/pinb501TD_design.ozr`<br>`per/pin/pinb501_design.ozr`<br>`per/pin/pinb502A_design.ozr`<br>`per/pin/pinb502B_design.ozr`<br>`per/pin/pinb502P1_design.ozr`<br>`per/pin/pinb502P2_design.ozr`<br>`per/pin/pinb502TA_design.ozr`<br>`per/pin/pinb502TB_design.ozr`<br>`per/pin/pinb502TC_design.ozr`<br>`per/pin/pinb502TD_design.ozr`<br>`per/pin/pinb502_design.ozr`<br>`per/pin/pinb503A_design.ozr`<br>`per/pin/pinb503B_design.ozr`<br>`per/pin/pinb503P1_design.ozr`<br>`per/pin/pinb503P2_design.ozr`<br>`per/pin/pinb503TA_design.ozr`<br>`per/pin/pinb503TB_design.ozr`<br>`per/pin/pinb503TC_design.ozr`<br>`per/pin/pinb503TD_design.ozr`<br>`per/pin/pinb503_design.ozr`<br>`per/pin/pinb504_design.ozr`<br>`per/pin/pinb505_design.ozr`<br>`per/pin/pinb506_design.ozr`<br>`per/pin/pinb507_design.ozr`<br>`per/pin/pinb508_design.ozr`<br>`per/pin/pinb5xx{bnsgbn}_design.ozr` (패턴 · 후보 108개) | 경로 일부를 변수로 조합 |
| `per/pera/pera300.jsp` | 인사 > 인력운영 > 제증명발급 > 제증명 신청 (`/pera/pera300`) | 10 | `per/pin/pinc200_design(career).ozr`<br>`per/pin/pinc200_design(career_kor).ozr`<br>`per/pin/pinc200_design(jingsubu_2006).ozr`<br>`per/pin/pinc200_design(office).ozr`<br>`per/pin/pinc200_design(office_eng).ozr`<br>`per/pin/pinc200_design(office_kor).ozr`<br>`per/pin/pinc200_design(source_tax).ozr`<br>`per/pin/pinc200_design(tax).ozr`<br>`per/pin/pinc200_design(tax_eng).ozr`<br>`per/pin/pinc200_design(tax_kor).ozr` |  |
| `per/pera/pera310Dtl.jsp` | (상위 화면) 인사 > 인력운영 > 제증명발급 > 제증명 발행 (`/pera/pera310`) | 10 | `per/pin/pinc200_design(career).ozr`<br>`per/pin/pinc200_design(career_kor).ozr`<br>`per/pin/pinc200_design(jingsubu_2006).ozr`<br>`per/pin/pinc200_design(office).ozr`<br>`per/pin/pinc200_design(office_eng).ozr`<br>`per/pin/pinc200_design(office_kor).ozr`<br>`per/pin/pinc200_design(source_tax).ozr`<br>`per/pin/pinc200_design(tax).ozr`<br>`per/pin/pinc200_design(tax_eng).ozr`<br>`per/pin/pinc200_design(tax_kor).ozr` |  |
| `per/pera/pera400.jsp` | 인사 > 인력운영 > 인적자원보고서 > 인적자원보고서 (`/pera/pera400`) | 13 | `per/pin/pine100.ozr`<br>`per/pin/pine200.ozr`<br>`per/pin/pine300.ozr`<br>`per/pin/pine400.ozr`<br>`per/pin/pine500.ozr`<br>`per/pin/pine600_design.ozr`<br>`per/pin/pine610_design.ozr`<br>`per/pin/pine700_design.ozr`<br>`per/pin/pine710_design.ozr`<br>`per/pin/pine720_design.ozr`<br>`per/pin/pine800_design.ozr`<br>`per/pin/pine830_design.ozr`<br>`per/pin/pine900_design.ozr` |  |
| `per/perb/perb110.jsp` | 인사 > 채용관리 > 신입사원 채용 > 단계별 전형결과 (`/perb/perb110`) | 2 | `per/ins/insa200.ozr`<br>`per/ins/insa210.ozr` |  |
| `per/perb/perb120.jsp` | 연결 메뉴 미확인 | 2 | `per/ins/insa610_design(adonew1t).ozr`<br>`per/ins/insa620_design(adonew1t).ozr` |  |
| `per/perb/perb210.jsp` | 인사 > 채용관리 > 경력사원 채용 > 단계별 전형결과 (`/perb/perb210`) | 3 | `per/ins/insb200.ozr`<br>`per/ins/insb210.ozr`<br>`per/ins/insb230.ozr` |  |
| `per/perb/perb220.jsp` | 연결 메뉴 미확인 | 3 | `per/ins/insb510_design(adoint2t).ozr`<br>`per/ins/insb511_design(adoint2t).ozr`<br>`per/ins/insb520_design(adoint2t).ozr` |  |
| `per/perb/perb230.jsp` | 인사 > 채용관리 > 경력사원 채용 > 직급/연봉 협의서 (`/perb/perb230`) | 1 | `per/ins/insb610_design(adopay).ozr` |  |
| `per/perb/perb310.jsp` | 인사 > 채용관리 > 실습생 채용 > 단계별 전형결과 (`/perb/perb310`) | 2 | `per/ins/insd200.ozr`<br>`per/ins/insd210.ozr` |  |
| `per/perb/perb410.jsp` | 인사 > 채용관리 > 면접관리 > 면접계획 (`/perb/perb410`) | 1 | `per/ins/inse410_design.ozr` |  |
| `per/perb/perb420.jsp` | 인사 > 채용관리 > 면접관리 > 면접평가 (`/perb/perb420`) | 3 | `per/ins/insa210.ozr`<br>`per/ins/insb210.ozr`<br>`per/ins/inse420_design.ozr` |  |
| `per/perb/perb440.jsp` | 인사 > 채용관리 > 면접관리 > 면접결과 (`/perb/perb440`) | 1 | `per/ins/inse440_design.ozr` |  |
| `per/perc/perc120.jsp` | 인사 > 복무관리 > 근태관리 > 년차사용촉진 안내 출력 (`/perc/perc120`) | 1 | `per/por/porb600_design.ozr` |  |
| `per/perc/perc130.jsp` | 인사 > 복무관리 > 근태관리 > 년차사용촉진(계획일) (`/perc/perc130`) | 1 | `per/por/porb700_design.ozr` |  |
| `per/perc/perc240.jsp` | 인사 > 복무관리 > 잔업관리 > 잔업교통비 청구서 (`/perc/perc240`) | 1 | `per/por/porb400_design2.ozr` |  |
| `per/perc/perc250.jsp` | 인사 > 복무관리 > 잔업관리 > 부서별 잔,특근 실적집계 (`/perc/perc250`) | 1 | `per/por/porb500_design.ozr` |  |
| `per/perc/perc260.jsp` | 인사 > 복무관리 > 잔업관리 > 개인별 잔업실적 (`/perc/perc260`) | 1 | `per/por/porb410_design.ozr` |  |
| `per/perd/perd230.jsp` | 인사 > 평가관리 > 승격 > 승격사정조서 입력 (`/perd/perd230`) | 5 | `per/par/parc300_mpr.ozr`<br>`per/par/parc350_mpr.ozr` (후보)<br>`per/par/parc360_mpr.ozr` (후보)<br>`per/par/parc370_mpr.ozr` (후보)<br>`per/par/parc380_mpr.ozr` (후보) | 경로 일부를 변수로 조합 |
| `per/perd/perd310.jsp` | 인사 > 평가관리 > 고과현황 > 고과취득현황 (`/perd/perd310`) | 1 | `per/par/para910.ozr` |  |
| `per/perd/perd410.jsp` | 인사 > 평가관리 > 역량고과 > 고과대상자 관리 (`/perd/perd410`) | 1 | `per/par/para200_design.ozr` |  |
| `per/pere/pere300.jsp` | 인사 > 교육관리 > 교육신청 승인 (`/pere/pere300`) | 1 | `per/dev/deva300_design.ozr` |  |

#### exp

| JSP(JS) | 연결 메뉴 | ozr 수 | 호출 ozr | 비고 |
|---|---|---:|---|---|
| `exp/expa/expa101.jsp` | 경비 > 부서경비관리 > 부서경비 사용내역 (`/expa/expa101`) | 2 | `exp/expa101_1.ozr`<br>`exp/expa101_3.ozr` |  |
| `exp/expa/expa103.jsp` | 경비 > 부서경비관리 > 부서장별 예산/실적 조회 (`/expa/expa103`) | 3 | `exp/expa103_1.ozr`<br>`exp/expa103_2.ozr`<br>`exp/expa103_3.ozr` | 접두어 `/serp` |
| `exp/expb/expb102.jsp` | 경비 > 전도금관리 > 전도금 사용내역 (`/expb/expb102`) | 2 | `exp/expb102_1.ozr`<br>`exp/expb102_3.ozr` | 접두어 `/serp` |
| `exp/expb/expb103.jsp` | 경비 > 전도금관리 > 시내교통비 내역 (`/expb/expb103`) | 3 | `exp/expb103_1.ozr`<br>`exp/expb103_2.ozr`<br>`exp/expb103_3.ozr` | 접두어 `/serp` |
| `exp/expb/expb109.jsp` | 경비 > 전도금관리 > 전도금 신청/실적 조회 (`/expb/expb109`) | 1 | `exp/expb109.ozr` | 접두어 `/serp` |
| `exp/expc/expc101.jsp` | 연결 메뉴 미확인 | 2 | `exp/expc101_1.ozr`<br>`exp/expc101_2.ozr` |  |
| `exp/expc/expc103.jsp` | 연결 메뉴 미확인 | 1 | `exp/expc101_2.ozr` |  |
| `exp/expc/expc105.jsp` | 연결 메뉴 미확인 | 1 | `exp/expc105.ozr` | 접두어 `/serp` |
| `exp/expd/expd101.jsp` | 경비 > 출장관리 > 시내교통비 관리 (`/expd/expd101`) | 2 | `exp/expd101_1.ozr`<br>`exp/expd101_4.ozr` | 접두어 `/serp` |
| `exp/expd/expd103.jsp` | 경비 > 출장관리 > 국내출장비(정산) (`/expd/expd103`) | 3 | `exp/expd103_1.ozr`<br>`exp/expd103_2.ozr`<br>`exp/expd103_4.ozr` | 접두어 `/serp` |
| `exp/expd/expd106Dtl.jsp` | (상위 화면) 경비 > 출장관리 > 해외출장비(정산) (`/expd/expd106`) | 1 | `exp/expd106_1.ozr` | 접두어 `serp` |
| `exp/expd/expd108.jsp` | 경비 > 출장관리 > 출장비내역 조회 (`/expd/expd108`) | 2 | `exp/expd108.ozr`<br>`gam/gamf200_1.ozr` | 접두어 `/serp` |
| `exp/expe/expe102Rpt.jsp` | 연결 메뉴 미확인 | 1 | `exp/expe102.ozr` |  |
| `exp/expf/expf101.jsp` | 연결 메뉴 미확인 | 0 | ~~`exp/expf101_1.ozr`~~<br>~~`exp/expf101_2.ozr`~~ | 파일 없음 |
| `exp/expg/expg101.jsp` | 경비 > 보증보험관리 > 보증보험관리 (`/expg/expg101`) | 1 | `exp/expg101.ozr` | 접두어 `/serp` |
| `exp/exph/exph101.jsp` | 경비 > 보증보험관리 > 손해배상공제 (`/exph/exph101`) | 3 | `exp/exph101_1.ozr`<br>`exp/exph101_2.ozr`<br>`gam/gamf200_1.ozr` | 접두어 `/serp` |

#### prj

| JSP(JS) | 연결 메뉴 | ozr 수 | 호출 ozr | 비고 |
|---|---|---:|---|---|
| `prj/prja/prja100Dtl.jsp` | (상위 화면) 프로젝트 > 프로젝트 등록 관리 > 프로젝트 현황 (`/prja/prja100`) | 1 | `prj/prj/prja140.ozr` |  |
| `prj/prja/prja150Dtl.jsp` | 연결 메뉴 미확인 | 1 | `prj/prj/prja140.ozr` |  |
| `prj/prja/prja200.jsp` | 연결 메뉴 미확인 | 1 | `prj/prj/prja150_mpr.ozr` |  |
| `prj/prjd/prjd200.jsp` | 연결 메뉴 미확인 | 4 | `prj/prj/PRJD190.ozr`<br>`prj/prj/prjd170_mpr.ozr`<br>`prj/prj/prjd171_mpr.ozr`<br>`prj/prj/prjd180_mpr.ozr` | 대소문자 불일치 `prjd190.ozr` → `PRJD190.ozr` |
| `prj/prje/prje100Dtl.jsp` | 연결 메뉴 미확인 | 8 | `prj/prj/dajachg_mpr.ozr` (후보)<br>`prj/prj/dajanew_mpr.ozr` (후보)<br>`prj/prj/prje151_mpr.ozr` (후보)<br>`prj/prj/prje152_mpr.ozr` (후보)<br>`prj/prj/prje156_mpr.ozr` (후보)<br>`prj/prj/prje164_mpr.ozr` (후보)<br>`prj/prj/prje165_mpr.ozr` (후보)<br>`prj/prj/prje166_mpr.ozr` (후보) | 경로 일부를 변수로 조합 |
| `prj/prje/prje200.jsp` | 프로젝트 > 외주관리 > 외주계약 > 외주실적현황 (`/prje/prje200`) | 10 | `prj/prj/prje210_mpr.ozr` (후보)<br>`prj/prj/prje220_mpr.ozr` (후보)<br>`prj/prj/prje230_mpr.ozr` (후보)<br>`prj/prj/prje240_mpr.ozr` (후보)<br>`prj/prj/prje250_mpr.ozr` (후보)<br>`prj/prj/prje260_mpr.ozr` (후보)<br>`prj/prj/prje270_mpr.ozr` (후보)<br>`prj/prj/prje280_mpr.ozr` (후보)<br>`prj/prj/prje290_mpr.ozr` (후보)<br>`prj/prj/prje300_mpr.ozr` (후보) | 경로 일부를 변수로 조합 |
| `prj/prje/prje500Dtl.jsp` | 연결 메뉴 미확인 | 8 | `prj/prj/dajachg_mpr.ozr` (후보)<br>`prj/prj/dajanew_mpr.ozr` (후보)<br>`prj/prj/prje151_mpr.ozr` (후보)<br>`prj/prj/prje152_mpr.ozr` (후보)<br>`prj/prj/prje156_mpr.ozr` (후보)<br>`prj/prj/prje164_mpr.ozr` (후보)<br>`prj/prj/prje165_mpr.ozr` (후보)<br>`prj/prj/prje166_mpr.ozr` (후보) | 경로 일부를 변수로 조합 |
| `prj/prje/prje600Dtl.jsp` | (상위 화면) 프로젝트 > 외주관리 > 외주계약 > 계약진행현황 (`/prje/prje600`) | 4 | `prj/prj/ctecont2cpd.ozr` (후보)<br>`prj/prj/ctecontcpd.ozr` (후보)<br>`prj/prj/ctecontmulti2cpd.ozr` (후보)<br>`prj/prj/ctecontmulticpd.ozr` (후보) | 경로 일부를 변수로 조합 |
| `prj/prje/prje610Dtl.jsp` | 연결 메뉴 미확인 | 1 | `prj/prj/contcdcpd.ozr` |  |
| `prj/prje/prje630Dtl.jsp` | 연결 메뉴 미확인 | 1 | `prj/prj/paymentsign.ozr` |  |
| `prj/prjf/prjf100Dtl.jsp` | 연결 메뉴 미확인 | 1 | `prj/prj/prjf150_mpr.ozr` (후보) | 경로 일부를 변수로 조합 |
| `prj/prjf/prjf730Dtl.jsp` | (상위 화면) 프로젝트 > 협력회사 > 협력회사관리 (`/prjf/prjf730`) | 1 | `prj/prj/prjf150_mpr.ozr` (후보) | 경로 일부를 변수로 조합 |
| `prj/prjf/prjf735Dtl.jsp` | (상위 화면) 프로젝트 > 협력회사 > 협력회사신청관리 (`/prjf/prjf735`) | 0 |  | 경로 일부를 변수로 조합 |

#### qse

| JSP(JS) | 연결 메뉴 | ozr 수 | 호출 ozr | 비고 |
|---|---|---:|---|---|
| `qse/qseb/qseb110.jsp` | 안전보건 > 중대재해처벌법 > 안전활동추진계획 (`/qseb/qseb110`) | 1 | `prj/qse/qseb110.ozr` |  |
| `qse/qseb/qseb120.jsp` | 안전보건 > 중대재해처벌법 > 안전활동추진실적 (`/qseb/qseb120`) | 1 | `prj/qse/qseb120.ozr` |  |
| `qse/qseb/qseb420.jsp` | 안전보건 > 중대재해처벌법 > 자체위험성평가 > 위험성평가표 작성 (`/qseb/qseb420`) | 2 | `prj/qse/qseb420.ozr`<br>`prj/qse/qseb430.ozr` |  |
| `qse/qseb/qseb440.jsp` | 안전보건 > 중대재해처벌법 > 자체위험성평가 > 감소대책 및 실행계획 (`/qseb/qseb440`) | 1 | `prj/qse/qseb440.ozr` |  |
| `qse/qseb/qseb450.jsp` | 안전보건 > 중대재해처벌법 > 자체위험성평가 > 감소대책 및 이행실적 (`/qseb/qseb450`) | 1 | `prj/qse/qseb450.ozr` |  |
| `qse/qsec/qsec130.jsp` | 안전보건 > 공사현황 > 순회점검일지 (`/qsec/qsec130`) | 1 | `prj/qse/qsec130.ozr` |  |
| `qse/qsed/qsed300Dtl.jsp` | (상위 화면) 안전보건 > 안전관리 > 시정지시서(안전) (`/qsed/qsed300`) | 1 | `prj/qse/qsed300.ozr` |  |
| `qse/qsee/qsee300Dtl.jsp` | (상위 화면) 안전보건 > 품질관리 > 시정지시서(품질) (`/qsee/qsee300`) | 1 | `prj/qse/qsee300.ozr` |  |
| `qse/qsee/qsee750.jsp` | 안전보건 > 안전용품관리 > 안전용품 출고 (`/qsee/qsee750`) | 0 | ~~`qse/qsee750.ozr`~~ | 파일 없음; 접두어 `/serp` |

#### gam

| JSP(JS) | 연결 메뉴 | ozr 수 | 호출 ozr | 비고 |
|---|---|---:|---|---|
| `gam/gama/gama300.jsp` | 인사 > 복리후생 > 자녀학자금 > 학자금 현황 (`/gama/gama300`) | 1 | `gam/gama300.ozr` | 접두어 `/serp` |
| `gam/gamb/gamb300.jsp` | 인사 > 복리후생 > 유치원교육비 > 유치원교육비 현황 (`/gamb/gamb300`) | 1 | `gam/gamb300.ozr` | 접두어 `/serp` |
| `gam/gamd/gamd300.jsp` | 인사 > 복리후생 > 경조금 > 경조금 접수/승인 (`/gamd/gamd300`) | 2 | `gam/gamd300_1.ozr`<br>`gam/gamd300_2.ozr` | 접두어 `/serp` |
| `gam/gamf/gamf100.jsp` | 연결 메뉴 미확인 | 2 | `gam/gamf100.ozr`<br>`gam/gamf200_1.ozr` | 접두어 `/serp` |
| `gam/gamf/gamf200.jsp` | 연결 메뉴 미확인 | 2 | `gam/gamf200_1.ozr`<br>`gam/gamf200_2.ozr` | 접두어 `/serp` |
| `gam/gamh/gamh600.jsp` | 인사 > 복리후생 > HAPPY ZONE > 부서별 신청내역 (`/gamh/gamh600`) | 1 | `gam/gamh600.ozr` | 접두어 `/serp` |

#### cms

| JSP(JS) | 연결 메뉴 | ozr 수 | 호출 ozr | 비고 |
|---|---|---:|---|---|
| `cms/cmsa/cmsa100Dtl.jsp` | (상위 화면) 프로젝트 > 실행관리 > 실행계획 > 실행 Simulation (`/cmsa/cmsa100`) | 2 | `prj/cms/cftha100_ns.ozr`<br>`prj/cms/cftha100_ns_mng.ozr` |  |
| `cms/cmsa/cmsa200.jsp` | 프로젝트 > 실행관리 > 실행계획 > 실행계획등록 (`/cmsa/cmsa200`) | 2 | `prj/cms/cftha100_n.ozr`<br>`prj/cms/cftha100_n_mng.ozr` |  |
| `cms/cmsc/cmsc100rep.jsp` | 프로젝트 > 실행관리 > 실행정산 > 실행정산 출력 (`/cmsc/cmsc100rep`) | 2 | `prj/cms/cfthb100_n.ozr`<br>`prj/cms/cfthb100_n_mng.ozr` |  |

#### pay

| JSP(JS) | 연결 메뉴 | ozr 수 | 호출 ozr | 비고 |
|---|---|---:|---|---|
| `pay/payb/payb100.jsp` | 인사 > 급여관리 > 지급액관리 > 급여지급내역조회 (`/payb/payb100`) | 3 | `pay/payb100_1.ozr`<br>`pay/payb100_2.ozr`<br>`pay/payb100_3.ozr` | 접두어 `/serp` |
| `pay/payb/payb300.jsp` | 인사 > 급여관리 > 지급액관리 > 급여조서출력(지급대장) (`/payb/payb300`) | 15 | `pay/payb300_1.ozr`<br>`pay/payb300_1_1.ozr`<br>`pay/payb300_1_2.ozr`<br>`pay/payb300_1_3.ozr`<br>`pay/payb300_1_4.ozr`<br>`pay/payb300_2.ozr`<br>`pay/payb300_2_1.ozr`<br>`pay/payb300_2_2.ozr`<br>`pay/payb300_2_3.ozr`<br>`pay/payb300_2_4.ozr`<br>`pay/payb300_3.ozr`<br>`pay/payb300_3_1.ozr`<br>`pay/payb300_3_2.ozr`<br>`pay/payb300_3_3.ozr`<br>`pay/payb300_3_4.ozr` |  |
| `pay/payc/payc200.jsp` | 인사 > 급여관리 > 급여현황 > 급여조회 (`/payc/payc200`) | 6 | `pay/payb100_1.ozr`<br>`pay/payb100_2.ozr`<br>`pay/payb100_3.ozr`<br>`pay/payb100_4.ozr`<br>`pay/payb100_5.ozr`<br>`pay/payb100_6.ozr` | 접두어 `/serp` |

#### eis

| JSP(JS) | 연결 메뉴 | ozr 수 | 호출 ozr | 비고 |
|---|---|---:|---|---|
| `eis/eisa/eisa200.jsp` | 프로젝트 > 계약/매출관리 > 수주/매출/외주 현황 (`/eisa/eisa200`) | 2 | `prj/mar/marc200.ozr`<br>`prj/mar/marc201.ozr` |  |
| `eis/eisc/eisc200Dtl.jsp` | (상위 화면) 인력/영업 > 영업정보 > 수주사전심사 (`/eisc/eisc200`) | 1 | `eis/eisc200.ozr` (후보) | 경로 일부를 변수로 조합 |

#### js

| JSP(JS) | 연결 메뉴 | ozr 수 | 호출 ozr | 비고 |
|---|---|---:|---|---|
| `js/module/per.lib.js` | 공통 JS, 여러 화면에서 사용 | 7 | `per/par/para400_design.ozr`<br>`per/par/para410_design.ozr`<br>`per/par/para420_design.ozr`<br>`per/par/pare300_design.ozr`<br>`per/par/pare310_design.ozr`<br>`per/par/pare330_design.ozr`<br>`per/par/pare331_design.ozr` | 접두어 `/serp` |

## 4. 제외 대상

개발참고 탭의 OZ Report 기본사용법 메뉴에 연결된 JSP 다. 시스템 탭의 샘플(`/guide/sampleGuide`)에 연결된 JSP 는 ozr 을 호출하지 않는다.

| JSP | 연결 메뉴 | ozr 수 | 호출 ozr | 비고 |
|---|---|---:|---|---|
| `co/guide/ozreport/ozReportExport.jsp` | 개발참고 > OZ Report > 기본사용법 > 리포트PDF-메일 (`/guide/ozReportExport`) | 4 | `co/guide/multi/multi01.ozr`<br>`co/guide/multi/multi02.ozr`<br>`co/guide/multi/multi03.ozr`<br>`co/guide/pict/ozPict02.ozr` |  |
| `co/guide/ozreport/ozReportMulti.jsp` | 개발참고 > OZ Report > 기본사용법 > 멀티리포트 (`/guide/ozReportMulti`) | 3 | `co/guide/multi/multi01.ozr`<br>`co/guide/multi/multi02.ozr`<br>`co/guide/multi/multi03.ozr` |  |
| `co/guide/ozreport/ozReportPicts.jsp` | 개발참고 > OZ Report > 기본사용법 > 사진리포트 (`/guide/ozReportPicts`) | 1 | `co/guide/pict/ozPict02.ozr` |  |
| `co/guide/ozreport/ozReportSearch.jsp` | 개발참고 > OZ Report > 기본사용법 > 리포트 조회화면 (`/guide/ozReportSearch`) | 1 | `co/guide/ozDBProps.ozr` |  |

호출이 확인되지 않은 제외 대상 ozr 2개: `co/guide/guide01.ozr`, `co/guide/test.ozr` (6-3).

## 5. 확인된 문제

모두 대상 JSP 의 문제이며, 제외 대상에는 해당 사항이 없다.

| 구분 | JSP(JS) | 내용 | 영향 |
|---|---|---|---|
| 파일 없음 | `exp/expf/expf101.jsp` 944·958행 | `exp/expf101_1.ozr`, `exp/expf101_2.ozr` 호출, 파일 없음 | 해당 출력 불가 |
| 파일 없음 | `qse/qsee/qsee750.jsp` 470행 | `/serp/qse/qsee750.ozr` 호출, 파일 없음 | 해당 출력 불가 |
| 대소문자 | `prj/prjd/prjd200.jsp` 168행 | `prjd190.ozr` 호출, 실제 파일은 `PRJD190.ozr` (호출된 것으로 처리) | Windows 는 열림, 대소문자 구분 서버는 못 찾을 수 있음 |
| 접두어 불일치 | 21개 파일 (exp·gam·pay·qse 의 JSP 와 `per.lib.js`) | `/serp/…`·`serp/…` 로 호출(49건). 나머지 254건은 `samoocm_serp/…`. 이 워크스페이스의 `oz/report` 에는 `samoocm_serp` 만 있음 | OZ 서버에 `serp` 경로가 따로 없으면 열리지 않음. 서버 설정은 미확인 |
| 호출처 없음 | `prj/prjf/prjf735Dtl.jsp` 994행 | `setPrint()` 가 정의만 있고 호출 없음 | 죽은 코드로 보임 |
| 조합 호출 | `per/pera/pera230.jsp`, `pera240.jsp` | `pinb5xx` + 데이터 `BNSTYPE` + `_design.ozr` 로 경로 조합 | `per/pin` 호출 ozr 은 개별 특정 불가 |
| 메뉴 연결 미확인 | 17개 JSP (3-2 표의 「연결 메뉴 미확인」) | 메뉴 URL 과 이름이 맞는 JSP 도, 상위 화면도 찾지 못함 | 메뉴 정보 화면의 URL–PATH 로 확인 필요 |

## 6. 호출이 확인되지 않은 ozr

### 6-1. 동적 조합 호출 확인

ozr 경로·파일명을 변수로 조합하는 곳을 모두 찾아, 조합에 쓰이는 값이 무엇인지 확인했다. 아래 표 밖의 호출은 모두 경로 전체가 문자열로 적혀 있다. Java·XML 에는 ozr 이름이 없고, `MainController.page_Ozviewer` 는 `rptName` 을 바꾸지 않고 그대로 암호화해 넘긴다.

| JSP(JS) | 조합 | 변수 값의 출처 | 확인 결과 |
|---|---|---|---|
| `per/pera/pera230.jsp` 1077~1112행, `pera240.jsp` 647~682행 | `per/pin/pinb510`~`pinb554`(15개 버전) + `bnsgbn` + `_design.ozr` | `bnsgbn = data.BNSTYPE`: 그리드 「상여지급」 콤보(`ComboCode: schCd`)의 코드값, DB 코드 | 패턴에 맞는 파일 중 직접 적힌 것을 뺀 108개를 호출 후보로 처리. 코드값 범위를 알 수 없어 개별 확정 불가 |
| `per/perd/perd230.jsp` 432행 | `per/par/parc` + `printType` + `_mpr.ozr` | 라디오 `PRINTTYPE` 값: 301~306(→ `parc300_mpr.ozr` 고정), 350, 360, 370, 380 | `parc350`·`360`·`370`·`380_mpr.ozr` 호출 확정. `parc390_mpr.ozr` 은 라디오에 390 이 없어 호출되지 않음 |
| `eis/eisc/eisc200Dtl.jsp` 1869행 | `eis/` + `odiName` + `.ozr` | `setPrint("eisc200")` 한 곳 | `eis/eisc200.ozr` 확정 |
| `prj/prje/prje100Dtl.jsp` 2514행, `prje500Dtl.jsp` 2900행 | `prj/prj/` + `ozrName` + `.ozr` | 같은 파일의 분기마다 문자열 대입(`prje151_mpr` 등 8개) | 8개 확정 |
| `prj/prje/prje200.jsp` 631행 | `prj/prj/` + `odiName` + `.ozr` | 버튼이 `setPrint("prje210_mpr")` 등 문자열로 호출 | 10개 확정 |
| `prj/prje/prje600Dtl.jsp` 736행 | `prj/prj/` + `fileName` + `.ozr` | 분기마다 문자열 대입 (`ctecontcpd` 등 4개) | 4개 확정 |
| `prj/prjf/prjf100Dtl.jsp` 1258행, `prjf730Dtl.jsp` 1022행 | `prj/prj/` + `odiName` + `.ozr` | `setPrint("prjf150_mpr")` | `prjf150_mpr.ozr` 확정 |
| `prj/prjf/prjf735Dtl.jsp` 1006행 | `prj/prj/` + `odiName` + `.ozr` | `setPrint()` 정의만 있고 호출 없음 | 호출 없음 |
| `exp/expe/expe102Rpt.jsp` 102행 | 입력칸 `odzPath` 값을 그대로 사용 | 기본값 `samoocm_serp/exp/expe102.ozr`, 화면에서 값을 바꿀 수 있음 | `expe102.ozr` 확정. 사용자가 입력하는 다른 경로는 확인 불가 |

- 결과: 동적 조합으로 6-2 의 ozr 이 호출되는 근거는 찾지 못했다. 다만 `PRJD190.ozr` 는 `prjd200.jsp` 가 소문자 `prjd190.ozr` 로 부르는 것이어서 호출된 것으로 옮겼고, `parc390_mpr.ozr` 는 호출 후보에서 미확인으로 옮겼다.
- 확인하지 못한 것: DB·화면 입력으로 ozr 이름이 정해지는 경우(`BNSTYPE` 값, 사용자가 입력하는 경로). 호출이 확인되지 않은 ozr 의 파일명을 ozr·odi 554개의 내용에서 검색했으나 참조하는 곳이 없었다.

### 6-2. 대상 (41개)

| 폴더 | 개수 | ozr |
|---|---:|---|
| `exp` | 12 | `expa101_2.ozr`<br>`expb100.ozr`<br>`expb101.ozr`<br>`expb102_2.ozr`<br>`expd101_2.ozr`<br>`expd105.ozr`<br>`expd105_1.ozr`<br>`expd105_2.ozr`<br>`expd105_3.ozr`<br>`expd105_4.ozr`<br>`expd106_2.ozr`<br>`expd106_3.ozr` |
| `per/ins` | 5 | `insa220.ozr`<br>`insa500_design(adoint2t).ozr`<br>`insa610_design(adonew1t)_2.ozr`<br>`insb220_design(adooldat).ozr`<br>`insc110_design(permpw).ozr` |
| `per/par` | 11 | `para400_design1.ozr`<br>`para411_design.ozr`<br>`para422_design.ozr`<br>`para500.ozr`<br>`para510.ozr`<br>`para920.ozr`<br>`para930.ozr`<br>`parb300_design.ozr`<br>`parb310_design.ozr`<br>`parc300_mpr(excep).ozr`<br>`parc390_mpr.ozr` |
| `per/pin` | 7 | `pina100_design(dept).ozr`<br>`pina100_design.ozr`<br>`pina100_design2.ozr`<br>`pina200_design.ozr`<br>`pinb500_design.ozr`<br>`pinc200_design(tax)_bak.ozr`<br>`pinf200_design.ozr` |
| `per/por` | 5 | `pora500(2006)_design.ozr`<br>`pora500_design.ozr`<br>`pora510_design.ozr`<br>`pora520_design.ozr`<br>`porb400_design.ozr` |
| `prj/cms` | 1 | `cfthb100.ozr` |

### 6-3. 제외 (2개)

| 폴더 | 개수 | ozr |
|---|---:|---|
| `co/guide` | 2 | `guide01.ozr`<br>`test.ozr` |
