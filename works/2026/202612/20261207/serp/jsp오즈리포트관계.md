# serp JSP 와 오즈리포트(ozr) 관계 요약

- 기준: `hmp202061207A-serp\plc\src\main` 의 JSP·JS 와 `WEB-INF/oz/report/samoocm_serp` 의 ozr 366개를 문자열 검색으로 대조했다. 조회: 2026-12-08.
- ozr 구분: [serp메뉴트리.md](serp메뉴트리.md) 의 대상·제외 대상 구분을 따른다. 제외 대상이 아닌 JSP·JS 가 호출하는 ozr 이 **대상 ozr**, 제외 대상 메뉴(개발참고 탭 전체, 시스템 탭의 샘플)의 JSP 가 호출하는 ozr 이 **제외 대상 ozr**, 어느 JSP·JS 에서도 호출이 확인되지 않은 ozr 이 **고아 ozr** 이다.

## 1. 호출 구조

| 단계 | 구성요소 | 내용 | 위치 |
|---|---|---|---|
| 1 | JSP·JS | `rptName`(ozr 경로)·`odiName`·`odiArgs`·`formArgs` 를 만들어 공통 함수 호출. 경로는 JSP 안에 문자열로 직접 들어 있음 | `WEB-INF/jsp/**`, `resources/js/module/per.lib.js` |
| 2 | 공통 JS 함수 | `gfnOpenFormOzWindow`(화면 안 iframe `ozFormView`) · `gfnOpenOzWindow`(팝업) · `gfnOpenLayerOzWindow`(레이어). 일부는 모듈 공통 함수 `prjfnSetPrint`·`perfnSetPrint`·`perfnSetRptGoga` 경유 | `resources/js/app.util.min.js`, `resources/js/module/prj.lib.js`, `per.lib.js` |
| 3 | 컨트롤러 | POST `/ozViewer` → `rptName`·`odiName`·`odiArgs`·사용자 정보를 암호화해 뷰에 전달 | `MainController.java` `page_Ozviewer` |
| 4 | 뷰 | 암호화된 값으로 OZ 뷰어 실행 | `WEB-INF/jsp/include/ozviewer.jsp` |
| 5 | OZ 서버 | `spring.ozcfg.urldPath` 의 OZ 서버가 ozr 을 읽어 렌더링 | `application.yml` (`http://192.168.1.23:3030/oz90/`) |

## 2. 수치 요약

| 구분 | 정의 | ozr 수 | 호출 JSP(JS) 수 |
|---|---|---:|---:|
| [대상 ozr](#3-대상-ozr) | 제외 대상이 아닌 JSP·JS 가 호출 | 318 | 79 |
| [제외 대상 ozr](#4-제외-대상-ozr) | 제외 대상 메뉴(개발참고 > OZ Report 기본사용법)의 JSP 가 호출 | 5 | 4 |
| [고아 ozr](#5-고아-ozr) | 어느 JSP·JS 에서도 호출이 확인되지 않음 | 43 | - |
| **합계** | | **366** | **83** |

- 호출 JSP(JS) 83개는 JSP 82개와 JS 1개(`per.lib.js`)다. 대상은 79개, 제외 대상은 4개다.
- 호출 확인: 경로가 JSP·JS 에 문자열로 있거나, 변수 조합으로 호출되는 것. `pera230`·`pera240` 의 `pinb5xx` + 코드값 조합은 코드값이 DB 에서 정해지지만 호출이 확인됐다(6-1).
- 고아 ozr 43개는 ozr 폴더 `exp`·`per`·`prj` 의 41개와, 개발참고 샘플 성격인 `co/guide` 폴더의 2개다.

## 3. 대상 ozr

제외 대상이 아닌 JSP·JS 79개가 호출하는 ozr 318개다.

### 3-1. 모듈별 요약

| 모듈(JSP 폴더) | 호출 파일 수 | 호출 ozr 수 |
|---|---:|---:|
| per | 26 | 208 |
| exp | 16 | 26 |
| prj | 13 | 31 |
| qse | 9 | 9 |
| gam | 6 | 8 |
| cms | 3 | 6 |
| pay | 3 | 21 |
| eis | 2 | 3 |
| js (`per.lib.js`) | 1 | 7 |

- 모듈 JSP 폴더와 ozr 폴더는 일대일이 아니다. `qse`·`cms` JSP 는 ozr 폴더 `prj` 아래 파일을 호출한다. 호출 ozr 수에는 변수 조합으로 호출되는 것이 포함된다.

### 3-2. JSP(JS)별 호출 ozr

ozr 경로는 `samoocm_serp` 아래 상대 경로다. 취소선은 파일이 없는 경로다. 「ozr 수」는 변수 조합으로 호출되는 것을 포함한 수다. 「변수 조합 확정」은 변수에 들어가는 값이 같은 파일에 문자열로 모두 적혀 있어 호출이 정해진 것이고, 「패턴 조합」은 `pera230`·`pera240` 처럼 `pinb5xx` 패턴에 DB 코드값이 붙어 만들어지는 이름이다.

#### per

| JSP(JS) | ozr 수 | 호출 ozr | 비고 |
|---|---:|---|---|
| `per/pera/pera100Dtl.jsp` | 3 | `per/ins/insa210.ozr`<br>`per/ins/insb210.ozr`<br>`per/pin/pina100.ozr` |  |
| `per/pera/pera150.jsp` | 4 | `per/pin/pina200_0_design.ozr`<br>`per/pin/pina200_1_design.ozr`<br>`per/pin/pina200_2_design.ozr`<br>`per/pin/pina200_3_design.ozr` |  |
| `per/pera/pera220.jsp` | 3 | `per/pin/pinb300_design.ozr`<br>`per/pin/pinb301_design.ozr`<br>`per/pin/pinb302_design.ozr` |  |
| `per/pera/pera230.jsp` | 148 | `per/pin/pinb500A_design.ozr`<br>`per/pin/pinb500B_design.ozr`<br>`per/pin/pinb500P1_design.ozr`<br>`per/pin/pinb500P2_design.ozr`<br>`per/pin/pinb500TA_design.ozr`<br>`per/pin/pinb500TB_design.ozr`<br>`per/pin/pinb500TC_design.ozr`<br>`per/pin/pinb500TD_design.ozr`<br>`per/pin/pinb501A_design.ozr`<br>`per/pin/pinb501B_design.ozr`<br>`per/pin/pinb501P1_design.ozr`<br>`per/pin/pinb501P2_design.ozr`<br>`per/pin/pinb501TA_design.ozr`<br>`per/pin/pinb501TB_design.ozr`<br>`per/pin/pinb501TC_design.ozr`<br>`per/pin/pinb501TD_design.ozr`<br>`per/pin/pinb501_design.ozr`<br>`per/pin/pinb502A_design.ozr`<br>`per/pin/pinb502B_design.ozr`<br>`per/pin/pinb502P1_design.ozr`<br>`per/pin/pinb502P2_design.ozr`<br>`per/pin/pinb502TA_design.ozr`<br>`per/pin/pinb502TB_design.ozr`<br>`per/pin/pinb502TC_design.ozr`<br>`per/pin/pinb502TD_design.ozr`<br>`per/pin/pinb502_design.ozr`<br>`per/pin/pinb503A_design.ozr`<br>`per/pin/pinb503B_design.ozr`<br>`per/pin/pinb503P1_design.ozr`<br>`per/pin/pinb503P2_design.ozr`<br>`per/pin/pinb503TA_design.ozr`<br>`per/pin/pinb503TB_design.ozr`<br>`per/pin/pinb503TC_design.ozr`<br>`per/pin/pinb503TD_design.ozr`<br>`per/pin/pinb503_design.ozr`<br>`per/pin/pinb504_design.ozr`<br>`per/pin/pinb505_design.ozr`<br>`per/pin/pinb506_design.ozr`<br>`per/pin/pinb507_design.ozr`<br>`per/pin/pinb508_design.ozr`<br>`per/pin/pinb5xx{bnsgbn}_design.ozr` (패턴 조합 · 108개) | 경로 일부를 변수로 조합 |
| `per/pera/pera240.jsp` | 148 | `per/pin/pinb500A_design.ozr`<br>`per/pin/pinb500B_design.ozr`<br>`per/pin/pinb500P1_design.ozr`<br>`per/pin/pinb500P2_design.ozr`<br>`per/pin/pinb500TA_design.ozr`<br>`per/pin/pinb500TB_design.ozr`<br>`per/pin/pinb500TC_design.ozr`<br>`per/pin/pinb500TD_design.ozr`<br>`per/pin/pinb501A_design.ozr`<br>`per/pin/pinb501B_design.ozr`<br>`per/pin/pinb501P1_design.ozr`<br>`per/pin/pinb501P2_design.ozr`<br>`per/pin/pinb501TA_design.ozr`<br>`per/pin/pinb501TB_design.ozr`<br>`per/pin/pinb501TC_design.ozr`<br>`per/pin/pinb501TD_design.ozr`<br>`per/pin/pinb501_design.ozr`<br>`per/pin/pinb502A_design.ozr`<br>`per/pin/pinb502B_design.ozr`<br>`per/pin/pinb502P1_design.ozr`<br>`per/pin/pinb502P2_design.ozr`<br>`per/pin/pinb502TA_design.ozr`<br>`per/pin/pinb502TB_design.ozr`<br>`per/pin/pinb502TC_design.ozr`<br>`per/pin/pinb502TD_design.ozr`<br>`per/pin/pinb502_design.ozr`<br>`per/pin/pinb503A_design.ozr`<br>`per/pin/pinb503B_design.ozr`<br>`per/pin/pinb503P1_design.ozr`<br>`per/pin/pinb503P2_design.ozr`<br>`per/pin/pinb503TA_design.ozr`<br>`per/pin/pinb503TB_design.ozr`<br>`per/pin/pinb503TC_design.ozr`<br>`per/pin/pinb503TD_design.ozr`<br>`per/pin/pinb503_design.ozr`<br>`per/pin/pinb504_design.ozr`<br>`per/pin/pinb505_design.ozr`<br>`per/pin/pinb506_design.ozr`<br>`per/pin/pinb507_design.ozr`<br>`per/pin/pinb508_design.ozr`<br>`per/pin/pinb5xx{bnsgbn}_design.ozr` (패턴 조합 · 108개) | 경로 일부를 변수로 조합 |
| `per/pera/pera300.jsp` | 10 | `per/pin/pinc200_design(career).ozr`<br>`per/pin/pinc200_design(career_kor).ozr`<br>`per/pin/pinc200_design(jingsubu_2006).ozr`<br>`per/pin/pinc200_design(office).ozr`<br>`per/pin/pinc200_design(office_eng).ozr`<br>`per/pin/pinc200_design(office_kor).ozr`<br>`per/pin/pinc200_design(source_tax).ozr`<br>`per/pin/pinc200_design(tax).ozr`<br>`per/pin/pinc200_design(tax_eng).ozr`<br>`per/pin/pinc200_design(tax_kor).ozr` |  |
| `per/pera/pera310Dtl.jsp` | 10 | `per/pin/pinc200_design(career).ozr`<br>`per/pin/pinc200_design(career_kor).ozr`<br>`per/pin/pinc200_design(jingsubu_2006).ozr`<br>`per/pin/pinc200_design(office).ozr`<br>`per/pin/pinc200_design(office_eng).ozr`<br>`per/pin/pinc200_design(office_kor).ozr`<br>`per/pin/pinc200_design(source_tax).ozr`<br>`per/pin/pinc200_design(tax).ozr`<br>`per/pin/pinc200_design(tax_eng).ozr`<br>`per/pin/pinc200_design(tax_kor).ozr` |  |
| `per/pera/pera400.jsp` | 13 | `per/pin/pine100.ozr`<br>`per/pin/pine200.ozr`<br>`per/pin/pine300.ozr`<br>`per/pin/pine400.ozr`<br>`per/pin/pine500.ozr`<br>`per/pin/pine600_design.ozr`<br>`per/pin/pine610_design.ozr`<br>`per/pin/pine700_design.ozr`<br>`per/pin/pine710_design.ozr`<br>`per/pin/pine720_design.ozr`<br>`per/pin/pine800_design.ozr`<br>`per/pin/pine830_design.ozr`<br>`per/pin/pine900_design.ozr` |  |
| `per/perb/perb110.jsp` | 2 | `per/ins/insa200.ozr`<br>`per/ins/insa210.ozr` |  |
| `per/perb/perb120.jsp` | 2 | `per/ins/insa610_design(adonew1t).ozr`<br>`per/ins/insa620_design(adonew1t).ozr` |  |
| `per/perb/perb210.jsp` | 3 | `per/ins/insb200.ozr`<br>`per/ins/insb210.ozr`<br>`per/ins/insb230.ozr` |  |
| `per/perb/perb220.jsp` | 3 | `per/ins/insb510_design(adoint2t).ozr`<br>`per/ins/insb511_design(adoint2t).ozr`<br>`per/ins/insb520_design(adoint2t).ozr` |  |
| `per/perb/perb230.jsp` | 1 | `per/ins/insb610_design(adopay).ozr` |  |
| `per/perb/perb310.jsp` | 2 | `per/ins/insd200.ozr`<br>`per/ins/insd210.ozr` |  |
| `per/perb/perb410.jsp` | 1 | `per/ins/inse410_design.ozr` |  |
| `per/perb/perb420.jsp` | 3 | `per/ins/insa210.ozr`<br>`per/ins/insb210.ozr`<br>`per/ins/inse420_design.ozr` |  |
| `per/perb/perb440.jsp` | 1 | `per/ins/inse440_design.ozr` |  |
| `per/perc/perc120.jsp` | 1 | `per/por/porb600_design.ozr` |  |
| `per/perc/perc130.jsp` | 1 | `per/por/porb700_design.ozr` |  |
| `per/perc/perc240.jsp` | 1 | `per/por/porb400_design2.ozr` |  |
| `per/perc/perc250.jsp` | 1 | `per/por/porb500_design.ozr` |  |
| `per/perc/perc260.jsp` | 1 | `per/por/porb410_design.ozr` |  |
| `per/perd/perd230.jsp` | 5 | `per/par/parc300_mpr.ozr`<br>`per/par/parc350_mpr.ozr` (변수 조합 확정)<br>`per/par/parc360_mpr.ozr` (변수 조합 확정)<br>`per/par/parc370_mpr.ozr` (변수 조합 확정)<br>`per/par/parc380_mpr.ozr` (변수 조합 확정) | 경로 일부를 변수로 조합 |
| `per/perd/perd310.jsp` | 1 | `per/par/para910.ozr` |  |
| `per/perd/perd410.jsp` | 1 | `per/par/para200_design.ozr` |  |
| `per/pere/pere300.jsp` | 1 | `per/dev/deva300_design.ozr` |  |

#### exp

| JSP(JS) | ozr 수 | 호출 ozr | 비고 |
|---|---:|---|---|
| `exp/expa/expa101.jsp` | 2 | `exp/expa101_1.ozr`<br>`exp/expa101_3.ozr` |  |
| `exp/expa/expa103.jsp` | 3 | `exp/expa103_1.ozr`<br>`exp/expa103_2.ozr`<br>`exp/expa103_3.ozr` | 접두어 `/serp` |
| `exp/expb/expb102.jsp` | 2 | `exp/expb102_1.ozr`<br>`exp/expb102_3.ozr` | 접두어 `/serp` |
| `exp/expb/expb103.jsp` | 3 | `exp/expb103_1.ozr`<br>`exp/expb103_2.ozr`<br>`exp/expb103_3.ozr` | 접두어 `/serp` |
| `exp/expb/expb109.jsp` | 1 | `exp/expb109.ozr` | 접두어 `/serp` |
| `exp/expc/expc101.jsp` | 2 | `exp/expc101_1.ozr`<br>`exp/expc101_2.ozr` |  |
| `exp/expc/expc103.jsp` | 1 | `exp/expc101_2.ozr` |  |
| `exp/expc/expc105.jsp` | 1 | `exp/expc105.ozr` | 접두어 `/serp` |
| `exp/expd/expd101.jsp` | 2 | `exp/expd101_1.ozr`<br>`exp/expd101_4.ozr` | 접두어 `/serp` |
| `exp/expd/expd103.jsp` | 3 | `exp/expd103_1.ozr`<br>`exp/expd103_2.ozr`<br>`exp/expd103_4.ozr` | 접두어 `/serp` |
| `exp/expd/expd106Dtl.jsp` | 1 | `exp/expd106_1.ozr` | 접두어 `serp` |
| `exp/expd/expd108.jsp` | 2 | `exp/expd108.ozr`<br>`gam/gamf200_1.ozr` | 접두어 `/serp` |
| `exp/expe/expe102Rpt.jsp` | 1 | `exp/expe102.ozr` |  |
| `exp/expf/expf101.jsp` | 0 | ~~`exp/expf101_1.ozr`~~<br>~~`exp/expf101_2.ozr`~~ | 파일 없음 |
| `exp/expg/expg101.jsp` | 1 | `exp/expg101.ozr` | 접두어 `/serp` |
| `exp/exph/exph101.jsp` | 3 | `exp/exph101_1.ozr`<br>`exp/exph101_2.ozr`<br>`gam/gamf200_1.ozr` | 접두어 `/serp` |

#### prj

| JSP(JS) | ozr 수 | 호출 ozr | 비고 |
|---|---:|---|---|
| `prj/prja/prja100Dtl.jsp` | 1 | `prj/prj/prja140.ozr` |  |
| `prj/prja/prja150Dtl.jsp` | 1 | `prj/prj/prja140.ozr` |  |
| `prj/prja/prja200.jsp` | 1 | `prj/prj/prja150_mpr.ozr` |  |
| `prj/prjd/prjd200.jsp` | 4 | `prj/prj/PRJD190.ozr`<br>`prj/prj/prjd170_mpr.ozr`<br>`prj/prj/prjd171_mpr.ozr`<br>`prj/prj/prjd180_mpr.ozr` | 대소문자 불일치 `prjd190.ozr` → `PRJD190.ozr` |
| `prj/prje/prje100Dtl.jsp` | 8 | `prj/prj/dajachg_mpr.ozr` (변수 조합 확정)<br>`prj/prj/dajanew_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje151_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje152_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje156_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje164_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje165_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje166_mpr.ozr` (변수 조합 확정) | 경로 일부를 변수로 조합 |
| `prj/prje/prje200.jsp` | 10 | `prj/prj/prje210_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje220_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje230_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje240_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje250_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje260_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje270_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje280_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje290_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje300_mpr.ozr` (변수 조합 확정) | 경로 일부를 변수로 조합 |
| `prj/prje/prje500Dtl.jsp` | 8 | `prj/prj/dajachg_mpr.ozr` (변수 조합 확정)<br>`prj/prj/dajanew_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje151_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje152_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje156_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje164_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje165_mpr.ozr` (변수 조합 확정)<br>`prj/prj/prje166_mpr.ozr` (변수 조합 확정) | 경로 일부를 변수로 조합 |
| `prj/prje/prje600Dtl.jsp` | 4 | `prj/prj/ctecont2cpd.ozr` (변수 조합 확정)<br>`prj/prj/ctecontcpd.ozr` (변수 조합 확정)<br>`prj/prj/ctecontmulti2cpd.ozr` (변수 조합 확정)<br>`prj/prj/ctecontmulticpd.ozr` (변수 조합 확정) | 경로 일부를 변수로 조합 |
| `prj/prje/prje610Dtl.jsp` | 1 | `prj/prj/contcdcpd.ozr` |  |
| `prj/prje/prje630Dtl.jsp` | 1 | `prj/prj/paymentsign.ozr` |  |
| `prj/prjf/prjf100Dtl.jsp` | 1 | `prj/prj/prjf150_mpr.ozr` (변수 조합 확정) | 경로 일부를 변수로 조합 |
| `prj/prjf/prjf730Dtl.jsp` | 1 | `prj/prj/prjf150_mpr.ozr` (변수 조합 확정) | 경로 일부를 변수로 조합 |
| `prj/prjf/prjf735Dtl.jsp` | 0 |  | 경로 일부를 변수로 조합 |

#### qse

| JSP(JS) | ozr 수 | 호출 ozr | 비고 |
|---|---:|---|---|
| `qse/qseb/qseb110.jsp` | 1 | `prj/qse/qseb110.ozr` |  |
| `qse/qseb/qseb120.jsp` | 1 | `prj/qse/qseb120.ozr` |  |
| `qse/qseb/qseb420.jsp` | 2 | `prj/qse/qseb420.ozr`<br>`prj/qse/qseb430.ozr` |  |
| `qse/qseb/qseb440.jsp` | 1 | `prj/qse/qseb440.ozr` |  |
| `qse/qseb/qseb450.jsp` | 1 | `prj/qse/qseb450.ozr` |  |
| `qse/qsec/qsec130.jsp` | 1 | `prj/qse/qsec130.ozr` |  |
| `qse/qsed/qsed300Dtl.jsp` | 1 | `prj/qse/qsed300.ozr` |  |
| `qse/qsee/qsee300Dtl.jsp` | 1 | `prj/qse/qsee300.ozr` |  |
| `qse/qsee/qsee750.jsp` | 0 | ~~`qse/qsee750.ozr`~~ | 파일 없음; 접두어 `/serp` |

#### gam

| JSP(JS) | ozr 수 | 호출 ozr | 비고 |
|---|---:|---|---|
| `gam/gama/gama300.jsp` | 1 | `gam/gama300.ozr` | 접두어 `/serp` |
| `gam/gamb/gamb300.jsp` | 1 | `gam/gamb300.ozr` | 접두어 `/serp` |
| `gam/gamd/gamd300.jsp` | 2 | `gam/gamd300_1.ozr`<br>`gam/gamd300_2.ozr` | 접두어 `/serp` |
| `gam/gamf/gamf100.jsp` | 2 | `gam/gamf100.ozr`<br>`gam/gamf200_1.ozr` | 접두어 `/serp` |
| `gam/gamf/gamf200.jsp` | 2 | `gam/gamf200_1.ozr`<br>`gam/gamf200_2.ozr` | 접두어 `/serp` |
| `gam/gamh/gamh600.jsp` | 1 | `gam/gamh600.ozr` | 접두어 `/serp` |

#### cms

| JSP(JS) | ozr 수 | 호출 ozr | 비고 |
|---|---:|---|---|
| `cms/cmsa/cmsa100Dtl.jsp` | 2 | `prj/cms/cftha100_ns.ozr`<br>`prj/cms/cftha100_ns_mng.ozr` |  |
| `cms/cmsa/cmsa200.jsp` | 2 | `prj/cms/cftha100_n.ozr`<br>`prj/cms/cftha100_n_mng.ozr` |  |
| `cms/cmsc/cmsc100rep.jsp` | 2 | `prj/cms/cfthb100_n.ozr`<br>`prj/cms/cfthb100_n_mng.ozr` |  |

#### pay

| JSP(JS) | ozr 수 | 호출 ozr | 비고 |
|---|---:|---|---|
| `pay/payb/payb100.jsp` | 3 | `pay/payb100_1.ozr`<br>`pay/payb100_2.ozr`<br>`pay/payb100_3.ozr` | 접두어 `/serp` |
| `pay/payb/payb300.jsp` | 15 | `pay/payb300_1.ozr`<br>`pay/payb300_1_1.ozr`<br>`pay/payb300_1_2.ozr`<br>`pay/payb300_1_3.ozr`<br>`pay/payb300_1_4.ozr`<br>`pay/payb300_2.ozr`<br>`pay/payb300_2_1.ozr`<br>`pay/payb300_2_2.ozr`<br>`pay/payb300_2_3.ozr`<br>`pay/payb300_2_4.ozr`<br>`pay/payb300_3.ozr`<br>`pay/payb300_3_1.ozr`<br>`pay/payb300_3_2.ozr`<br>`pay/payb300_3_3.ozr`<br>`pay/payb300_3_4.ozr` |  |
| `pay/payc/payc200.jsp` | 6 | `pay/payb100_1.ozr`<br>`pay/payb100_2.ozr`<br>`pay/payb100_3.ozr`<br>`pay/payb100_4.ozr`<br>`pay/payb100_5.ozr`<br>`pay/payb100_6.ozr` | 접두어 `/serp` |

#### eis

| JSP(JS) | ozr 수 | 호출 ozr | 비고 |
|---|---:|---|---|
| `eis/eisa/eisa200.jsp` | 2 | `prj/mar/marc200.ozr`<br>`prj/mar/marc201.ozr` |  |
| `eis/eisc/eisc200Dtl.jsp` | 1 | `eis/eisc200.ozr` (변수 조합 확정) | 경로 일부를 변수로 조합 |

#### js

| JSP(JS) | ozr 수 | 호출 ozr | 비고 |
|---|---:|---|---|
| `js/module/per.lib.js` | 7 | `per/par/para400_design.ozr`<br>`per/par/para410_design.ozr`<br>`per/par/para420_design.ozr`<br>`per/par/pare300_design.ozr`<br>`per/par/pare310_design.ozr`<br>`per/par/pare330_design.ozr`<br>`per/par/pare331_design.ozr` | 접두어 `/serp` |

## 4. 제외 대상 ozr

제외 대상 메뉴의 JSP 4개가 호출하는 ozr 5개다. 개발참고 탭의 OZ Report 기본사용법 메뉴에 연결된 JSP 이고, ozr 은 모두 `co/guide` 폴더에 있다. 시스템 탭의 샘플(`/guide/sampleGuide`)에 연결된 JSP 는 ozr 을 호출하지 않는다.

| JSP | ozr 수 | 호출 ozr | 비고 |
|---|---:|---|---|
| `co/guide/ozreport/ozReportExport.jsp` | 4 | `co/guide/multi/multi01.ozr`<br>`co/guide/multi/multi02.ozr`<br>`co/guide/multi/multi03.ozr`<br>`co/guide/pict/ozPict02.ozr` |  |
| `co/guide/ozreport/ozReportMulti.jsp` | 3 | `co/guide/multi/multi01.ozr`<br>`co/guide/multi/multi02.ozr`<br>`co/guide/multi/multi03.ozr` |  |
| `co/guide/ozreport/ozReportPicts.jsp` | 1 | `co/guide/pict/ozPict02.ozr` |  |
| `co/guide/ozreport/ozReportSearch.jsp` | 1 | `co/guide/ozDBProps.ozr` |  |

## 5. 고아 ozr

어느 JSP·JS 에서도 호출이 확인되지 않은 ozr 43개다. 대상·제외 대상 어느 쪽 JSP·JS 에서도 호출되지 않는다.

- 독립된 두 방식으로 재확인했다. 하나는 파일명·경로 문자열을 `src` 전체(JSP·JS·Java·XML·설정·ozr·odi)에서 전수 검색하는 방식이고, 다른 하나는 경로를 변수로 조합하는 호출을 따라가 조합 결과에 이 파일이 들어가는지 보는 방식이다. 두 방식 모두 43개 전부에서 호출 근거를 찾지 못했다.
- 43개 가운데 `per/pin/pinb500_design.ozr` 는 `pera230`·`pera240` 의 어떤 코드값 조합으로도 만들어지지 않는다(조합에 쓰는 번호 집합에 500 이 없고, 직접 적은 이름에도 없다). 짝인 `pinb500_query.odi` 도 참조가 없다.

### 5-1. 고아 ozr 목록

#### 대상 폴더 (41개)

| 폴더 | 개수 | ozr |
|---|---:|---|
| `exp` | 12 | `expa101_2.ozr`<br>`expb100.ozr`<br>`expb101.ozr`<br>`expb102_2.ozr`<br>`expd101_2.ozr`<br>`expd105.ozr`<br>`expd105_1.ozr`<br>`expd105_2.ozr`<br>`expd105_3.ozr`<br>`expd105_4.ozr`<br>`expd106_2.ozr`<br>`expd106_3.ozr` |
| `per/ins` | 5 | `insa220.ozr`<br>`insa500_design(adoint2t).ozr`<br>`insa610_design(adonew1t)_2.ozr`<br>`insb220_design(adooldat).ozr`<br>`insc110_design(permpw).ozr` |
| `per/par` | 11 | `para400_design1.ozr`<br>`para411_design.ozr`<br>`para422_design.ozr`<br>`para500.ozr`<br>`para510.ozr`<br>`para920.ozr`<br>`para930.ozr`<br>`parb300_design.ozr`<br>`parb310_design.ozr`<br>`parc300_mpr(excep).ozr`<br>`parc390_mpr.ozr` |
| `per/pin` | 7 | `pina100_design(dept).ozr`<br>`pina100_design.ozr`<br>`pina100_design2.ozr`<br>`pina200_design.ozr`<br>`pinb500_design.ozr`<br>`pinc200_design(tax)_bak.ozr`<br>`pinf200_design.ozr` |
| `per/por` | 5 | `pora500(2006)_design.ozr`<br>`pora500_design.ozr`<br>`pora510_design.ozr`<br>`pora520_design.ozr`<br>`porb400_design.ozr` |
| `prj/cms` | 1 | `cfthb100.ozr` |

#### 제외 대상 성격 폴더 `co/guide` (2개)

| 폴더 | 개수 | ozr |
|---|---:|---|
| `co/guide` | 2 | `guide01.ozr`<br>`test.ozr` |

## 6. 호출 확인 결과

ozr 경로·파일명을 변수로 조합하는 곳을 모두 찾아 조합에 쓰이는 값을 확인했고, 그 과정에서 드러난 문제를 함께 모았다. 결과를 확정·오류로 나눴다. 아래 표 밖의 호출은 모두 경로 전체가 문자열로 적혀 있다. Java·XML 에는 ozr 이름이 없고, `MainController.page_Ozviewer` 는 `rptName` 을 바꾸지 않고 그대로 암호화해 넘긴다. 모두 대상 JSP 의 내용이며 제외 대상에는 해당 사항이 없다.

| 구분 | 의미 | 건수 |
|---|---|---:|
| [확정](#6-1-확정) | 변수에 들어가는 값이 같은 파일에 모두 적혀 있거나 호출이 확인된 것 | 9 |
| [오류](#6-2-오류) | 호출 경로의 파일이 없거나 호출되지 않는 코드가 있는 것 | 3 |

### 6-1. 확정

| JSP(JS) | 조합 | 변수 값의 출처 | 확인 결과 |
|---|---|---|---|
| `per/pera/pera230.jsp` 1077~1112행, `pera240.jsp` 647~682행 | `per/pin/pinb510`~`pinb554`(15개 버전) + `bnsgbn` + `_design.ozr` | `bnsgbn = data.BNSTYPE`: 그리드 「상여지급」 콤보(`ComboCode: schCd`)의 코드값. 코드는 DB 테이블 `SYSCOD2T`(구분 `0038`)에서 정해져 저장소로는 코드 목록을 알 수 없음 | 호출 확인됨. 패턴에 맞는 파일 중 직접 적힌 것을 뺀 108개가 이 조합으로 호출됨 |
| `per/perd/perd230.jsp` 432행 | `per/par/parc` + `printType` + `_mpr.ozr` | 라디오 `PRINTTYPE` 값: 301~306(→ `parc300_mpr.ozr` 고정), 350, 360, 370, 380 | `parc300`·`350`·`360`·`370`·`380_mpr.ozr` 호출 확정. `parc390_mpr.ozr` 은 라디오에 390 이 없어 고아 |
| `per/pera/pera230.jsp` · `pera240.jsp` 의 `_1` 분기 | `pinb500`~`pinb508` 등 직접 적은 이름 | `empGbn`(AA·CA·P1·BB·P2·TA~TD 등) 분기마다 문자열 대입 | 직접 적힌 이름은 호출 확정(`BNSTYPE` 와 무관) |
| `eis/eisc/eisc200Dtl.jsp` 1869행 | `eis/` + `odiName` + `.ozr` | `setPrint("eisc200")` 한 곳 | `eis/eisc200.ozr` 확정 |
| `prj/prje/prje100Dtl.jsp` 2514행, `prje500Dtl.jsp` 2900행 | `prj/prj/` + `ozrName` + `.ozr` | 같은 파일의 분기마다 문자열 대입(`prje151_mpr` 등 8개) | 8개 확정 |
| `prj/prje/prje200.jsp` 631행 | `prj/prj/` + `odiName` + `.ozr` | 버튼이 `setPrint("prje210_mpr")` 등 문자열로 호출 | 10개 확정 |
| `prj/prje/prje600Dtl.jsp` 736행 | `prj/prj/` + `fileName` + `.ozr` | 분기마다 문자열 대입(`ctecontcpd` 등 4개) | 4개 확정 |
| `prj/prjf/prjf100Dtl.jsp` 1258행, `prjf730Dtl.jsp` 1022행 | `prj/prj/` + `odiName` + `.ozr` | `setPrint("prjf150_mpr")` | `prjf150_mpr.ozr` 확정 |
| `exp/expe/expe102Rpt.jsp` 102행 | 입력칸 `odzPath` 값을 그대로 사용 | 기본값 `samoocm_serp/exp/expe102.ozr` | `expe102.ozr` 확정. 화면 정상 작동 확인됨 |

- 동적 조합으로 5절의 고아 ozr 이 호출되는 근거는 찾지 못했다. `PRJD190.ozr` 는 `prjd200.jsp` 가 소문자 `prjd190.ozr` 로 부르지만 같은 파일로 보아 대상 ozr 로 처리했다.

### 6-2. 오류

| 구분 | JSP(JS) | 내용 | 영향 | 상태 |
|---|---|---|---|---|
| 파일 없음 | `exp/expf/expf101.jsp` 944·958행 | `exp/expf101_1.ozr`, `exp/expf101_2.ozr` 호출, 파일 없음 | 해당 출력 불가 | 확인됨 |
| 파일 없음 | `qse/qsee/qsee750.jsp` 470행 | `/serp/qse/qsee750.ozr` 호출, 파일 없음 | 해당 출력 불가 | 저장소 기준으로 파일 없음 |
| 호출처 없음 | `prj/prjf/prjf735Dtl.jsp` 994행 | `setPrint()` 정의만 있고 호출 없음. 경로 조합(`prj/prj/` + `odiName` + `.ozr`)은 1006행 | 해당 화면에서 출력 불가 | 잘못된 코드로 확인됨 |
