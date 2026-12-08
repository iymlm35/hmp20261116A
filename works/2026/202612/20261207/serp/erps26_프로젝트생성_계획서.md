# erps26 프로젝트 생성 계획서

- 작성일: 2026-12-08
- 대상: erps26 — erp-h 기반 신규 프로젝트. erp-h 의 공사(erp-cm)·하자(erp-cs)를 배제하고 serp(vPlus ERP · 휴먼플러스건축사무소)의 업무프로그램 315개를 hmp-core/platform 규칙으로 재작성해 탑재한다.
- 입력 문서(같은 폴더): `serp메뉴트리.md`(대상 315 · 제외 55) · `jsp오즈리포트관계.md`(대상 ozr 318 · 고아 43 · 오류 3) · `erps26_추가수집정보.md`(수집항목 A/H/C/M/R/W/G · 검토항목 P-01~P-03). `temp/` 폴더는 참조하지 않았다.
- 조사 근거: erp-h 저장소(products-erp-h) 실측과 팀 지식 서버(doc_search) 문서. 추측인 내용은 본문에 추측이라고 표시했다.

## 1. 전제 — 사용자 확정 결정 (2026-12-08 · 정본 `erps26_추가수집정보.md` §2-2)

| ID | 결정 |
|---|---|
| D-01 | 고객사 = 휴먼플러스건축사무소 |
| D-02 | DBMS = erp-h `app/src/main/resources/datasource.yml` local 프로필과 같은 서버·같은 데이터베이스(SQL Server · ERPH202611A). DB 클론 없음 |
| D-03 | 플랫폼 스키마 `HMP` 는 erp-h 와 공유 · 업무 스키마 `ERPS202612`(가칭) 신규 · `VPLUS40` 미사용 |
| D-04 | 컨버전 개발 단계 — 운영(동결·병행·오픈)은 고려하지 않음 |
| D-05 | erpadmin 으로 로그인·시험 후 사용자 지정 · 당분간 sysadmin = erpadmin |
| D-06 | serp 당시 인터페이스(결재·더존 ERP10·문자)는 접속 불가 → hmp-core 기능 사용, 없으면 향후 개발 |
| D-07 | OZ 서버 미사용 · hmp-core 리포트만. 쿼리는 odi 에서 추출, 표시는 ozr 참조 → 부족하면 Aside 로 화면 실행 확인 → 불가 시 별도 리포트 |
| D-08 | 외부 연계(NICE·PKI·DRM 등)·타 owner/DB 링크 대상 이관 안 함 |
| D-09 | 상용 구성요소는 erp-h 기준 — serp 의 IBSheet7·DEXT5·PKI 계약 현황 수집 안 함 |

**작업 ID 체계**: 수집·검토항목(A-/H-/C-/M-/R-/W-/G- 와 P-01~P-03)은 `erps26_추가수집정보.md` 의 ID 를 그대로 쓴다. 이 계획서의 실행 작업은 장별 접두 **B-**(클론) · **DB-**(DB 구성) · **MG-**(데이터 이관) · **RW-**(프로그램 재작성) · **RP-**(리포트) · **MN-**(메뉴·권한)을 쓴다.

## 2. 전체 구성 — 병렬 트랙·총 공수·임계 경로

### 2-1. 병렬 트랙

작업은 6개 트랙으로 나누고, 트랙 안에서도 각 장의 작업표에 적은 스트림 단위로 병렬 수행한다(병렬 위주 원칙). 예상시간은 전부 「개발자 1인+AI 지원」 기준 요소시간(h)이다.

| 트랙 | 내용(장) | 공수 | 착수 조건 | 병렬 관계 |
|---|---|---:|---|---|
| T1 기반 | 3장 Spring Boot 클론(B-*) | 19h | 즉시(가칭 진행 가능) | T2 와 동시 착수 |
| T2 DB 구성 | 4장 DBMS 구성(DB-*) | 29h | A-06·H-01 일부 대기 | T1 과 동시, T1 기동 검증(B-07)의 선행 |
| T3 데이터 이관 | 5장 serp→ERPS202612(MG-*) | 119h | 스트림 A 는 즉시 · 본 이관은 C-01 | T1·T2 와 완전 병렬(임계 48h) |
| T4 재작성 | 6장 프로그램 315(RW-*) | 1653h | 준비(RW-01~08)는 T1 직후 · 본 재작성은 파일럿+이관 후 | 내부 6개 스트림(ST1~ST6) 병렬 |
| T5 리포트 | 7장 ozr→hmp-core(RP-*) | 492h | 초기 병렬 A 는 즉시 · 본전환은 RP-05·06·07 후 | 내부 4개 스트림 병렬 · T4 와 병렬 |
| T6 메뉴·권한 | 8장 메뉴·권한·명칭충돌(MN-*) | 57h | MN-01(H-01·H-02)이 최선행 | 3갈래 병렬 · T4 묶음 완료마다 등록 반복 |
| **합계** | | **2369h** | | |

### 2-2. 임계 경로와 달력 기간

- **임계 경로**: H-01·H-02 결정 → T1 클론·T2 스키마/데이터소스 등록 → 기동 검증(B-07) → RW-01 파일럿 → **본 재작성 최장 스트림 ST4(RW-14 · 470h)** → 메뉴·권한 검증(MN-12) · 리포트 합류(RP-15). 재작성 트랙이 전체 기간을 지배한다.
- **달력 추정**(1스트림 = 1인+AI · 8h/일): 준비 단계(T1+T2+파일럿+이관 임계) 약 2~3주. 본 단계는 재작성 6 스트림 + 리포트 4 스트림을 동시 가동하면 최장 스트림 ST4 470h ≈ 59 작업일, **전체 약 14~16주**. 스트림 수를 줄이면 기간은 그에 비례해 늘어난다(총량 2369h 고정). 수치는 파일럿(RW-01)·실측(C-03·C-05) 후 재산정한다.
- **차단 대기 중 진행 원칙**: 외부 의존(아래 2-3)이 막혀도 각 트랙의 「즉시 착수 가능」 작업(MG 스트림 A · RP 초기 병렬 A · MN 대조 스트림 · DB-04 코드 조사)을 먼저 소진한다.

### 2-3. 선행 결정·수집 의존 (출처: `erps26_추가수집정보.md` §3)

| 의존 | 막는 작업 | 비고 |
|---|---|---|
| **H-01·H-02** system_id·tenant·메뉴 위치 | MN-01(최선행) · DB-03 · B-09 · DB-06 | 가장 급한 결정. 8장 §2 에 권장안(별도 system_id) 제시 |
| **C-01** serp DB 읽기 전용 접근 | MG-07 이후 본 이관 전체 · MN-09 · RP-03 · DB-09 | C-02(운영 동일 인스턴스 여부) 확인 전 SELECT 전용 |
| A-04·A-05·A-06 포트·Jenkins·도메인·MCP·스키마 권한 | B-08 · MG-05/DB-01 | 요청만 먼저 발행하면 다른 작업을 막지 않음 |
| W-01~W-03 hmp-core 결재·회계·메시징 지원 범위 | RW-02 매트릭스 분류 확정 | W-02(더존 대응 기능)는 팀 문서에서 미확인 — 플랫폼 질의 필요 |
| W-06·W-07 외부 포털 이식 여부·AS-IS 기준판 | RW-01·RW-02 착수, perb/prjf 보류분 | |
| C-07·C-09·C-11 암호화·첨부·마스킹 | MG-13·MG-14 | 주 경로(MG-12까지)는 막지 않음 |
| M-06·G-01 현업 확인 경로 | MN-05 판정 확정 · RW-06 | |
| R-08 Aside 의 serp(9070) 연결 | RP-12 화면 실행 확인 | 과거 조사에서 Aside 프로필 미연결 이력 있음(`erps26_추가수집정보.md` R-08) |

## 3. erp-h → erps26 클론 — Spring Boot 프로젝트 관점

### 1. 현 구조 요약 (근거: products-erp-h 실측)

- 루트 gradle 프로젝트 `erp`(`settings.gradle:8`), 단일 부트 모듈 `app`을 `erp-app` 으로 리네임(`settings.gradle:14`). Gradle 8.13 고정 게이트(`settings.gradle:4`), Java 21 toolchain(루트 `build.gradle:30`), Spring Boot 3.5.16(`app/build.gradle:2`).
- 업무모듈 jar 분할: 파일은 `app/src/main/**` 에 두고 `gradle/erp-modules.gradle` 패턴으로 `modules/{erp-common,erp-cm,erp-co,erp-cs}` 하위 프로젝트가 include, erp-app 은 같은 집합을 exclude. 빌드 속성 `-PerpModules`(기본 all · 빈 값 = 기반만, `app/build.gradle:150~155`), Jenkins 파라미터 `ERP_MODULES`.
- hmp 의존: 기본 Nexus 고정판(hmp-core 2.2.279 pin + feature 판 표 `hmpFeatureVersions`, `app/build.gradle:48~105,184`) · 로컬 개발만 `-PhmpLocal` composite build(`settings.gradle:32~40`). `checkHmpCoreJar`(pin 판·필수 클래스 검사) · `checkControllerAuth` · `checkLabelLanguages` · `checkAiContextSync` 게이트 존재.
- 배포: Jenkinsfile → bootJar → Kaniko 이미지 `registry.hmplus.io/platform/erp-h` → k8s `apps/erp-h-app`(매니페스트 정본은 별도 저장소 `k8s/apps/erp-h-app.yaml` · Secret `erp-h-env` · 도메인 erp-h.hmplus.io). 로컬 기동은 `restart.sh`/`restart.bat`(포트 8081 · bootRun · 기본 프로필 local).

### 2. 클론 방법 비교·권장안

| 방식 | 장점 | 단점 |
|---|---|---|
| (a) git 히스토리 포함 clone → 신규 원격 push → 식별자 치환 | erp-h 를 remote 로 유지해 이후 변경을 cherry-pick/merge 로 반영 가능(A-03 미정에 대응) · untracked 생성물(`build/`, `modules/*/bin/`, `hs_err_pid3284.log`)이 자동 제외 · 빌드 스탬프(`erpGitSha`, `app/build.gradle:352~374`)가 즉시 동작 | 저장소 용량에 H사 이력 포함 |
| (b) 스냅샷 복제 + 신규 git init | 저장소가 가볍고 이력이 깨끗함 | erp-h 이후 변경 반영이 수작업 패치로만 가능 · 생성물·임시물을 손으로 걸러야 함 |
| (c) subtree/filter-repo 등 이력 가공 | 용량·이력 절충 | 공수 대비 이득 없음(모듈 경계가 파일 이동 없이 패턴으로만 갈려 있어 경로 필터가 성립하지 않음) |

- 권장: (a) 히스토리 포함 clone. 결정 근거는 A-03(erp-h 이후 변경 반영 여부)이 미정이라는 점 — (a)만이 「반영한다」로 확정될 때 `git remote add erp-h … && git cherry-pick`/`merge` 경로를 열어 둠. 「반영 안 함」으로 확정돼도 손해는 저장소 용량뿐. 브랜치는 erp-h 관례대로 `main` 하나(`CLAUDE.md:9`).

### 3. 공사(erp-cm)·하자(erp-cs) 배제

- 확인: erp-cm 은 이미 `retired: true`(`gradle/erp-modules.gradle:31` · 2026-11-24 사용자 「erp-h 에서 공사 빌드에서 제외해」) — `erpModules=all` 이어도 싣지 않고 파일은 erp-app 에서도 계속 뺌. erps26 은 이 상태를 그대로 승계.
- erp-cs 배제 방식 비교:

| 방식 | 장단 |
|---|---|
| 소스 삭제 | 되돌릴 수 없고, cm·cs 패턴이 erp-app exclude 의 정의이기도 해서 삭제 시 erp-modules.gradle·app/build.gradle 를 함께 손봐야 함. 이득 없음 |
| `retired: true` 토글(권장) | erp-cm 과 같은 한 줄 변경 · jar 에도 erp-app 에도 안 실림 · 가역적 · erp-h 와 구조 대칭 유지 |
| `-PerpModules` 빈 값 운용 | 빌드마다 속성을 줘야 해 실수 한 번(기본값 all)에 하자 모듈이 실림 — 상시 배제 수단으로 부적합 |

- 배제 시 끊기는/남겨야 하는 연결(`gradle/erp-modules.gradle` 주석 실측):
  - co→cs 유일 의존 `hmplus/erp/co/dashboard/controller/DashBoardCSController.java` 는 erp-cs jar 에 실리도록 설계됨(:66~67, :86~87) — cs 를 빼면 함께 빠지고 erp-app 컴파일 영향 0(11/23 실측 「cs 를 뺀 빌드에서 erp-app 이 컴파일되도록」). 코드 수정 불필요.
  - 화면 `pages/co/dashBoardCS.js` 도 erp-cs jar 소속(:94) — 함께 빠짐. HMP 메뉴의 `db_dashBoardCS` 행은 DBMS 섹션에서 erps26 노출 제외 처리(H-01·H-02 와 연동).
  - cm SQL 조각 `mybatis/mapper/erp-cmd-fn.xml` 은 co 현장 대시보드 매퍼가 include 하므로 erp-app 에 남김(:54~55 resExclude) — 삭제 금지(빠지면 co 매퍼 전체 실패).
  - `erp-common` 의 `cmicst` 제외(:19~20)와 `erp-common-cmIcstRt.xml` 제외는 cm retired 상태에서 어느 jar 에도 안 실리는 현 동작 그대로 둠.
- 검증 기준: `-PerpModules=all`·`-PerpModules=` 두 조합 bootJar 에서 app.jar 안에 erp-cm·erp-cs jar 0, cm·cs 클래스 0, 매퍼 중복 0(작업기준서 §6 과 같은 방법 · `docs/work/cm-module/00-작업기준서.md`).

### 4. 식별자 치환 목록 (A-01 명칭 체계 미정 — 가칭 erps26, 치환 지점만 확정)

| 파일 | 항목 | 현재 값 |
|---|---|---|
| `settings.gradle` | rootProject.name · 모듈 리네임 | `erp` · `erp-app` → `erps26`·`erps26-app`(가칭). hmp 계열을 한 IDE 에 여럿 열 때 구분이 리네임의 목적이므로 erp-h 와 나란히 열리는 erps26 은 반드시 바꿈 |
| `build.gradle`(루트) | `project(':erp-app')` 참조 3곳(label 게이트·controller 게이트·check 연결) | 모듈명 변경 시 일괄 치환 |
| `app/build.gradle` | 빌드 스탬프 `module=erp-app`(:371) · `:erp-app:syncAiContext` 안내 문자열 | 〃 |
| `app/src/main/resources/application.yml` | `spring.application.name: erp`(:23) · `hmp.system-id: ERP`(:87) | system-id 는 H-01(erp-h 와 동일/별도) 결정에 따름 — 결정 전 치환 보류, 지점만 확정 |
| `app/src/main/resources/datasource.yml` | 치환하지 않음 | D-02 가 local 프로필 그대로 사용이므로 수정 대상 아님. 환경 차이는 `PLATFORM_DB_URL` 등 환경변수로만 해결 |
| `Jenkinsfile` | `IMAGE_REPO=platform/erp-h` · `K8S_DEPLOYMENT/CONTAINER=erp-h-app` · kaniko pod 이름 `kaniko-erp-h-*` · 회귀 `--system-id ERP`·허브 `erp-h-app.apps.svc.cluster.local`·자격증명 `erp-h-test-hub` · platform-hmp checkout 의 `replace('products-erp-h','platform-hmp')`(저장소 이름이 바뀌면 함께 수정) | 신규 Jenkins 작업·이미지 이름은 A-04 배정 결과로 확정 |
| k8s 매니페스트(별도 저장소 `k8s/apps/erp-h-app.yaml`) | Deployment·Secret `erp-h-env`·Traefik 도메인 erp-h.hmplus.io | erps26 용 신규 작성 — A-04(리드·인프라) |
| `.vscode/mcp.json` | MCP URL `https://erp-h.hmplus.io/ai/mcp` · `X-HMP-Repo: erp-h` · 환경변수 `HMP_MCP_KEY_ERP_H` | platform-hmp `bin/ai-client/sync_ai_client.py` 생성물 — 손수정 대신 erps26 등록 후 재생성(A-05) |
| `hmp-erp-h.code-workspace` | 파일명·설명 | `../hmp` 상대경로 구조는 유지(-PhmpLocal 전제) |
| `restart.sh`·`restart.bat` | 포트 8081 · 주석의 모듈명 | 새 포트는 A-04 배정 |
| `modules/*/src/main/resources/META-INF/hmp-module.properties` | `module-id=ERP_COMMON/ERP_CO/ERP_CS…` · `sets=erp` | HMP 스키마 공유(D-03)로 `deployment_module_feature` 키가 erp-h 와 충돌 가능 — H-01 결정과 묶어 유지/변경 판단 |
| `README.md`·`CLAUDE.md`·`AGENTS.md`·`.github/instructions-project/` | 저장소 설명·범위 문구 | erps26 범위(공사·하자 배제 · serp 탑재)로 재작성 |
| `docs/platform/`·`.github/instructions/` | 생성물 — 치환 금지 | `syncAiContext` 재실행으로만 갱신(`app/build.gradle:431~` · Sync 는 손 추가 파일을 지움) |

### 5. hmp 의존 방식 권장

- erp-h 의 이중 구조(`settings.gradle:23~31`)를 그대로 승계: CI·배포 = Nexus 고정판(hmp-core 2.2.279 pin + `hmpFeatureVersions` 표), 개발 PC = `-PhmpLocal` composite build. Jenkins 빌드에 `-PhmpLocal` 금지 규칙 포함.
- erps26 추가 원칙: 같은 `HMP` 스키마를 erp-h 와 공유(D-03)하므로 hmp 판을 erp-h 와 같은 판으로 맞춰 출발하고, 판 상향은 erp-h 와 동시 적용을 기본으로 함(H-05 수집 항목과 연결 — 서로 다른 판이 같은 HMP 스키마에 서로 다른 upgrade 를 넣는 위험 차단). `checkHmpCoreJar`·`checkAiContextSync` 게이트는 그대로 유지.

### 6. serp 재작성 모듈의 자리

- 기준: cm-module 작업기준서 §2 「업무모듈 1개 = gradle 하위 프로젝트 1개 = jar 1개 · erp-app 이 모아 app.jar 1개」, 파일은 옮기지 않고 `app/src/main/**` 에 두되 `gradle/erp-modules.gradle` 패턴으로 분할(`docs/work/cm-module/00-작업기준서.md`).
- 권장: serp 업무프로그램을 erp-app 에 직접 두지 않고 serp 메뉴트리 대분류 단위의 신규 하위 프로젝트 `modules/erps-<분류>`(가칭)로 탑재. 각 모듈은 `erp-modules.gradle` 에 스펙 항목 1개 + `settings.gradle` include + `modules/<id>/{build.gradle, META-INF/hmp-module.properties(module-id=ERPS_<분류> · depends-on ERP_COMMON)}` — 신규 모듈 추가 절차가 이미 정본에 정의됨(`gradle/erp-modules.gradle:8`). 이 구조여야 `-PerpModules`·`deployment_module_feature` 토글, 메뉴 게이팅, 모듈별 검증이 erp-h 와 같은 방식으로 작동함.
- 모듈 수(대분류별 분할 vs 초기 단일 `erps-sp` 후 분할)는 serp 메뉴트리 분석 섹션의 분류 확정 후 결정 — 1차 뼈대는 모듈 1개로 만들어 빌드 경로를 먼저 검증하는 방식을 권장(추측 아님, cm 탑재 때와 같은 순서).

### 7. 클론 직후 기동 검증 절차

1. `./gradlew :erps26-app:bootJar -PerpModules=all` 과 `-PerpModules=` 두 조합 빌드 성공 · app.jar 안 erp-cm·erp-cs 부재, erp-common·erp-co 존재, 클래스·매퍼 중복 0 확인(작업기준서 §6 방법).
2. `check`(게이트 4종: label·controller-auth·core-jar·ai-context) 통과 확인.
3. local 프로필 기동(`SPRING_PROFILES_ACTIVE` 기본 local · `restart.sh --port <새 포트>` 또는 bootRun) — 선행: DBMS 섹션의 `ERPS202612` 스키마·`HMP.datasource` 등록(D-02·D-03). datasource.yml 은 수정하지 않고 필요 시 환경변수로만 조정.
4. erpadmin 로그인(D-05) → 메뉴에서 공사·하자 메뉴 비노출, co 공통 화면(거래처·대시보드 등) 조회 동작, `db_dashBoardCS` 비노출 확인.
5. `/ai/mcp` 응답 확인(초기에는 localhost 손님 접속 · 정식 엔드포인트는 A-05 등록 후).

### 8. 이 섹션의 미결 연동 항목

- A-01(명칭 체계)·A-04(포트·Jenkins·도메인)·A-05(MCP 등록): 가칭으로 작업 진행 가능, 확정 시 치환 값만 바꿈.
- H-01(system_id·tenant)·H-05(hmp 판 방침): application.yml `system-id`·모듈 `module-id` 치환과 판 정책의 선행 조건.
- A-03(erp-h 이후 변경 반영): 권장안 (a)가 양쪽 결정을 모두 수용하므로 클론 착수를 막지 않음.

### 9. 작업 목록·예상 요소시간 (개발자 1인+AI 지원 기준)

| ID | 작업 | 예상(h) | 선행 | 병렬 메모 |
|---|---|---|---|---|
| B-01 | 히스토리 포함 clone → 신규 원격 push, `erp-h` remote 유지 설정(§2 권장안 (a)) | 1 | A-04(저장소 배정 — 가칭으로 선진행 가능) | 스트림① 시작점. 저장소명 가칭 진행, A-04 확정 시 remote URL 만 교체 |
| B-02 | erp-cs `retired: true` 토글(`gradle/erp-modules.gradle` 1줄) + cm SQL 조각 `erp-cmd-fn.xml` 잔존 확인(§3) | 0.5 | B-01 | 스트림① |
| B-03 | 식별자 치환 1차 — §4 표 중 코드측: `settings.gradle`(erps26·erps26-app)·루트 `build.gradle` 참조 3곳·`app/build.gradle` 스탬프·`restart.sh/bat` 포트·workspace 파일명. datasource.yml 은 치환 제외(D-02) | 2.5 | B-01 | 스트림①. B-02 와 같은 사람이 연속 수행(같은 gradle 파일군) |
| B-04 | 문서류 재작성 — `README.md`·`CLAUDE.md`·`AGENTS.md`·`.github/instructions-project/` 를 erps26 범위(공사·하자 배제·serp 탑재)로. `docs/platform/`·`.github/instructions/` 는 손대지 않고 syncAiContext 재생성 대상으로 표기 | 2 | B-01 | 스트림②(문서) — B-02~B-03 과 완전 병렬 가능 |
| B-05 | 빌드 검증 — `-PerpModules=all`·`-PerpModules=` 두 조합 bootJar: cm·cs jar/클래스 0, 매퍼 중복 0(작업기준서 §6 방법) + `check` 게이트 4종(label·controller-auth·core-jar·ai-context) 통과 | 2 | B-02, B-03 | 스트림① 수렴점. 실패 시 B-02/B-03 으로 루프 |
| B-06 | serp 수용 모듈 뼈대 1개 생성 — `modules/erps-sp`(가칭): `erp-modules.gradle` 스펙 1항목 + `settings.gradle` include + `hmp-module.properties`(module-id=ERPS_SP·depends-on ERP_COMMON) + 빈 모듈 포함 빌드 재검증(§6) | 3 | B-05 | 스트림①. 6장(serp 재작성)의 선행 작업 — 분류 확정 후 모듈 분할은 6장 작업으로 이관 |
| B-07 | local 기동 검증 — 환경변수로 DB 지정(datasource.yml 무수정), erpadmin 로그인, 공사·하자 메뉴·`db_dashBoardCS` 비노출, co 공통 화면 조회, `/ai/mcp` localhost 응답(§7 절차 1~5) | 3 | B-05 + DBMS 섹션의 `ERPS202612` 스키마·`HMP.datasource` 등록 작업 | 스트림①이지만 외부 선행이 DBMS 섹션에 있음 — DBMS 스트림과 랑데부 지점. B-06 과는 병렬 가능 |
| B-08 | 인프라측 치환 — `Jenkinsfile`(IMAGE_REPO·K8S 이름·회귀 system-id·허브·자격증명)·k8s 매니페스트 신규(`k8s/apps/erps26-app.yaml` 가칭·Secret·도메인)·`.vscode/mcp.json` 재생성(erps26 MCP 등록 후 sync_ai_client.py) | 4 | B-03, A-04, A-05 | 스트림③(인프라) — A-04·A-05 확정 대기. 확정 전에는 로컬 개발(B-05~B-07)을 막지 않음 |
| B-09 | system-id·module-id 치환 — `application.yml` `hmp.system-id`·`spring.application.name`, 모듈 `hmp-module.properties` `sets` 키(§4 보류분) + 재기동 확인 | 1 | B-07, H-01 | H-01(system_id·tenant) 확정 후 반영. 확정 전에는 ERP 값 그대로 기동(D-03 공유 스키마 전제) |

- 소계: **19h** (스트림① 12h · 스트림② 2h · 스트림③ 4h · H-01 후속 1h).
- 병렬 스트림 요약: **①코드**(B-01→B-02→B-03→B-05→{B-06 ∥ B-07}) · **②문서**(B-04, B-01 직후 착수) · **③인프라**(B-08, A-04·A-05 확정 시점부터). 임계 경로는 ① + DBMS 섹션 스키마 등록(B-07 의 외부 선행)이며, A-01/A-04/A-05/H-01 미결은 §8 대로 가칭 진행이 가능해 착수를 막지 않는다.
- 시간 산정 근거: B-01~B-06 은 §1~§6 실측 지점이 전부 특정돼 있어 탐색 비용이 없음(치환 지점 §4 표 고정). B-07 은 최초 기동 특성상 환경변수·스키마 연동 시행착오 1~2회를 포함한 추정. B-08 은 별도 저장소(k8s)·Jenkins 작업 생성을 포함한 추정이며 인프라 권한 대기 시간은 제외.

## 4. erp-h → erps26 클론 — DBMS 관점(스키마·설정 구성)

> 이 섹션은 erps26 쪽 DB "준비"만 다룬다. serp 데이터·객체의 실제 이관(추출·변환·적재)은 이관 섹션이 다룬다.

### 1. 목표 구성도 (D-02·D-03)

erps26 은 **새 데이터베이스를 만들지 않는다.** erp-h `app/src/main/resources/datasource.yml` 의 local 프로필과 같은 SQL Server 서버·같은 데이터베이스(**ERPH202611A**) 안에서 스키마만 나눈다.

```
SQL Server (datasource.yml local 프로필과 동일 서버)
└─ DB: ERPH202611A
   ├─ 스키마 HMP        ← 플랫폼 정본. erp-h · erps26 공유 (D-03)
   ├─ 스키마 VPLUS40    ← erp-h 업무 전용. erps26 은 사용하지 않음 — 읽기·쓰기·변경 모두 0 (D-03)
   └─ 스키마 ERPS202612 ← 신규(가칭). erps26 업무 전용 — serp 유래 표·시퀀스·함수·SP 전부 여기에
```

| 구분 | erp-h | erps26 |
|---|---|---|
| 플랫폼 DB(spring.datasource) | HMP 스키마 | 같은 HMP 스키마 공유 |
| 업무 스키마 | VPLUS40 | ERPS202612(신규) — VPLUS40 미사용 |
| 업무 DB 연결 방식 | `HMP.datasource` 행 기준 실행 중 동적 연결(부팅 yml 아님) | 동일 방식 — 근거 `docs/DEV-METHODOLOGY-v2.md` 5-9 「업무 DB 접속은 HMP.datasource 행 기준 동적 연결」 |
| datasource.yml | 수정하지 않음 | 수정 제안 금지 — 서버가 다른 환경에서 띄울 일이 생기면 환경변수(`PLATFORM_DB_URL` 등)로 해결 |

접속 계정·비밀번호는 이 계획서에 적지 않는다(datasource.yml·`HMP.datasource` 가 보유).

### 2. ERPS202612 스키마 생성 절차와 HMP.datasource 등록 (A-06·H-03)

**생성 절차** (선행: A-06 — 스키마 생성 권한·접속 계정 확보)

1. `CREATE SCHEMA ERPS202612` + 업무 접속 계정에 스키마 권한 GRANT(SELECT·INSERT·UPDATE·DELETE·EXECUTE) 스크립트 작성.
2. erp-h `db/` 폴더 관행을 그대로 따른다(근거 `db/cm-module/README.md` · `db/common-asis/` 파일명): **`<작업>-mssql.sql` + `-down` 짝**, 멱등(있으면 만들지 않음·기존 객체 변경 0), 객체 목록 `objects.tsv` 동반, 적용 전 `SET PARSEONLY ON` 구문 검사.
3. 적용은 쓰기 자격이 있는 자리가 리드 승인 뒤 수행(근거 `db/cm-module/README.md` §1 — VIBE-CODING §6 「DB 쓰기는 리드가 사용자 승인 뒤」 관행 준용). erps26 저장소에도 같은 구조의 `db/` 폴더를 만들어 스크립트를 커밋한다.

**HMP.datasource 등록 — H-03 권장안: 별도 행 신설**

실측(팀 MCP schema_info): `HMP.datasource` 의 PK 는 **(datasource_id, profile, system_id)** 이고 **스키마를 지정하는 칼럼은 없다**(스키마는 SQL 텍스트의 접두로 결정 — 3절). 선택지 비교:

| 선택지 | 내용 | 평가 |
|---|---|---|
| 기존 ERP:MAIN 활용 | erps26 이 system_id=ERP 로 erp-h 의 행을 같이 씀 | HMP 를 공유하므로 두 시스템이 **같은 행**을 읽게 됨. 풀 크기·타임아웃을 한쪽이 바꾸면 다른 쪽에 바로 영향(H-06 위반 소지). system_id 분리(H-01)와도 상충 |
| **별도 행 신설(권장)** | H-01 에서 확정될 erps26 전용 system_id(가칭 ERPS)로 (MAIN, 해당 profile, ERPS) 행 추가. db_url 은 같은 서버·같은 DB | erp-h 행 변경 0. 풀·설정 독립. 코드의 `@UseDataSource(systemId=…, datasourceId="MAIN")` 라우팅과 자연스럽게 맞음 |

권장 근거: 클론으로 넘어오는 코드에 `@UseDataSource(systemId = "ERP", datasourceId = "MAIN")` 가 **405곳** 하드코딩되어 있고(실측 grep, 예 `app/src/main/java/hmplus/erp/cm/cmd/service/ClosLstService.java:31`), HMP 공유 환경에서 기존 행을 같이 쓰면 설정 간섭이 구조적으로 생긴다. 별도 행이면 erp-h 영향이 0 이다. 단 **H-01(system_id 분리 여부)이 선행 결정**이며, 만약 H-01 이 "ERP 공유"로 결정되면 기존 행 재사용이 불가피하다 — 이 경우에도 스키마 구분은 SQL 접두로만 이뤄지므로 3절의 치환이 더 엄격히 검증되어야 한다(이 단락의 권장은 조사 근거에 따른 제안이고 최종 확정은 H-01·H-03 결정 사항).

### 3. 업무 스키마 지정 방식 전환 (P-03)

**방식 확인(실측)**: 업무 스키마는 설정이 아니라 **SQL 텍스트에 스키마 접두를 하드코딩**하는 방식이다. 팀 규칙 `.github/instructions/hmp-sql.instructions.md` 62행 — 「업무 표는 스키마를 붙여 씀(ERP `VPLUS40.` · 1,509/1,531파일) · 접두 없는 표는 접속 계정 기본 스키마로 풀려 MSSQL `dbo` 에서 실패함(04-sql-mapper-portability.md §5-4)」. `HMP.datasource` 행에는 스키마 칼럼이 없다(2절). SqlSessionFactory 는 플랫폼 core 하나(동적 라우팅)이고 erp 쪽은 매퍼 스캔만 더한다(`app/src/main/java/hmplus/erp/common/config/ErpMyBatisConfig.java`).

**VPLUS40 하드코딩 조사 결과**(빌드 산출물 `build/`·`bin/` 제외, grep 실측):

| 위치 | 건수 | 비고 |
|---|---|---|
| `app/src/main/resources/mybatis/mapper/*.xml` | 10,391건 / 386파일 | 대부분이 여기. 스키마 접두(`VPLUS40.표명`)·시퀀스(`NEXT VALUE FOR VPLUS40.SQ_…`)·함수 호출(`VPLUS40.STR_SUB` 등) |
| `app/src/main/java` | cm 4,899 · cs 68 · co 43 · common 7건 | 주석·애너테이션 SQL |
| `modules/erp-co`·`erp-common` | 2,128건 · 674건 | 모듈 분할본(파일은 app/src 에서 패턴 include — `gradle/erp-modules.gradle`) |
| `@UseDataSource(systemId="ERP")` | 405곳 | 스키마는 아니지만 system_id 전환 시 함께 치환 대상(2절) |

mapper XML 중 파일명 기준 cm·cs 계열을 빼면 3,837건/103파일이 남으나, 여기에는 파일명만으로 구분되지 않는 cm 소속(ebgt 실행예산 등)이 섞여 있어 **실제 erps26 잔존(공사·하자 제외 후) 치환 대상은 이보다 적을 것으로 추측**된다(추측임 — 모듈 경계 정본인 `gradle/erp-modules.gradle` include 패턴 기준 전수 조사가 DB-04 작업).

**ERPS202612 전환 방법**:

1. **신규 작성분(serp 재작성 프로그램)**: 처음부터 `ERPS202612.` 접두로 작성 — 팀 규칙 그대로, 전환 작업 자체가 없음.
2. **클론 잔존분(erp-co·erp-common·dashboard 등)**: 클론 초기화 단계에서 `VPLUS40.` → `ERPS202612.` 일괄 치환 + `@UseDataSource` system_id 치환(H-01 확정값) + 빌드·기동·화면 검증. 치환은 전수 조사(DB-04) 결과 목록에 대해서만 수행하고 건수를 전후 대조한다.
3. mybatis 전역 property(`${bizSchema}.` 식) 도입은 **비권장** — 팀 관행(리터럴 접두·1,509파일)과 어긋나고 erp-h 와의 diff 를 키운다. 플랫폼 스키마 접두를 property 로 받는 선례(`name-fragments.xml` 의 `s` 속성, hmp-sql.instructions.md 74행)는 공용 단편에 한정된 것이다.

주의: `VPLUS40` 에는 표만이 아니라 **함수(포터블 함수 층 `STR_SUB` 등)·시퀀스·SP** 가 있다. 잔존 코드가 부르는 함수·시퀀스는 ERPS202612 에 재생성해야 치환 후 실행이 된다(DB-11).

### 4. HMP 공유 리스크 통제 (H-04·H-05·H-06 · P-01·P-02)

| 리스크 | 통제 |
|---|---|
| H-04 CONFIG 충돌 | 실측: `HMP.config` PK = (category, config_key, profile, **system_id**). H-01 에서 system_id 를 분리하면 erps26 전용 설정은 **별도 system_id 행**으로 넣어 구조적으로 충돌이 없다. 도메인·URL 등 erp-h 값(ERP 행)을 그대로 읽는 키가 있는지 기동 단계에서 목록화해 리드 확인(DB-06). system_id 공유 결정 시에는 키 단위 충돌표를 만들어 승인 후 변경 |
| H-05 hmp 판 일치 | 같은 HMP 스키마에 서로 다른 hmp 판의 스키마 변경이 들어가면 안 된다. erps26 은 erp-h 와 **같은 hmp 고정판(Nexus pin)** 을 쓰고, 판 올림은 두 저장소를 같은 커밋 묶음으로 함께 올린다 — gradle 8.13 동시 고정 관행과 같은 원리(`settings.gradle` 머리 주석). 개발 중 `-PhmpLocal` 로컬 hmp 빌드도 같은 소스 기준 유지 |
| H-06 erp-h 영향 승인 | HMP 쓰기(메뉴·프로그램·권한·datasource·config 등록)는 전부 ① up/down 짝 스크립트로 작성 ② 기존 ERP(system_id) 행 변경 0 을 스크립트 조건(EXISTS/키 가드)으로 보장 ③ 리드 승인 뒤 쓰기 자격 자리가 적용 — `db/cm-module/README.md` 의 적용 통제·시드 관행(`ins_user_id = module:…` 표식, 기대 행 수 사전 명시·사후 대조)을 그대로 준용 |
| P-01 erp-co 가 읽는 업무 표 | erp-co 는 `VPLUS40.TCOZ_USR_INFO`(49회)·`TCOZ_DEPT_INFO`(43회) 등을 읽는다(근거: `erps26_추가수집정보.md` §4 P-01). erps26 에서는 이 참조가 3절 치환으로 `ERPS202612.` 를 보게 되므로, **동명 표를 ERPS202612 에 재생성하고 serp 데이터로 채우는 방향을 권장**(serp 에 같은 이름 표가 실재 — 이관 섹션과 연결). 빈 표로 두면 erp-co 공통 기능(사용자·부서 로스터 읽기, 예 `app/src/main/java/hmplus/erp/co/auth/mapper/UsrAuthInfoMapper.java`)이 빈 결과를 돌려주므로 기동 검증 항목에 포함 |
| P-02 동명 표 칼럼 정합 | 동명 표 5개(`TCOA_COMCODE`·`TCOA_TRADE`·`TCOZ_ATFL`·`TCOZ_DEPT_INFO`·`TCOZ_USR_INFO` — 근거: `erps26_추가수집정보.md` §4 P-02): ① erp-co·erp-common SQL 이 기대하는 칼럼 목록을 매퍼에서 추출 ② serp 쪽 DDL(C-03, 선행 C-01)과 칼럼 단위 대조 ③ 차이는 ERPS202612 DDL 에서 칼럼 보강 또는 뷰로 흡수하고, 흡수 불가면 재작성 검토 보고서(U4)에 올린다 |

원칙: **erp-h 쪽(VPLUS40·ERP system_id 행)은 변경 0.** erps26 작업이 erp-h 를 건드려야 하는 경우가 발견되면 D4(아키텍처 예외)로 중단하고 승인을 받는다.

### 5. serp(Oracle) 전용 요소가 erps26 DB 준비에 주는 제약 — 요약

상세 목록·변환 규칙은 데이터 이관 섹션이 다루고, 여기서는 **ERPS202612 스키마 준비에 주는 제약**만 적는다.

- ERPS202612 에는 표만 만들면 끝나지 않는다 — serp 가 쓰던 **시퀀스·함수·SP(188종)·뷰** 의 T-SQL 재작성본까지 만들어야 잔존 코드 치환(3절)과 재작성 프로그램이 돈다. 선례: erp-h 는 시퀀스를 `NEXT VALUE FOR` 로(`app/src/main/resources/mybatis/mapper/erp-approval-approval.xml:115`), Oracle 전용 함수는 포터블 함수 층(`VPLUS40.STR_SUB` 등)으로, SP 는 SP 모드 패턴(`docs/architecture/sp-asis-pattern-20261124.md` — MSSQL 은 마지막 SELECT 결과 집합 수신)으로 흡수했다. erps26 도 같은 패턴을 ERPS202612 에 적용한다.
- Oracle↔MSSQL 의미 차이(빈 문자열=NULL, 날짜형, NLS/정렬 collation, DUAL, `(+)` 외부조인 등)는 DDL·쿼리 변환 기준으로 이관 섹션에서 확정한다. DB 링크 대상·타 owner 객체는 만들지 않는다(D-08).
- 따라서 **DDL 변환 완료가 ERPS202612 객체 생성의 선행 조건**이며, 스키마 생성(DB-01·DB-02) 자체는 먼저 해 두고 객체는 이관 섹션 산출물이 나오는 대로 db/ 관행(up/down·objects.tsv)으로 적재한다.

### 작업 목록(이 섹션)

| ID | 작업 | 예상(h) | 선행 | 병렬 |
|---|---|---|---|---|
| DB-01 | ERPS202612 스키마 생성·권한 GRANT 스크립트(up/down·objects.tsv) 작성 | 2 | A-06 | 스트림① DB 준비 |
| DB-02 | 스키마 생성 적용·검증(리드 승인 경유) | 1 | DB-01 | 스트림① |
| DB-03 | HMP.datasource 등록안 확정·행 등록 스크립트(up/down) 작성·적용 | 2 | H-01·H-03·DB-02 | 스트림① |
| DB-04 | VPLUS40 참조 전수 조사 — erp-modules.gradle 모듈 경계 기준 잔존(co·common·기타) 파일·건수 확정 목록 | 4 | — | 스트림② 코드 조사(①과 병렬) |
| DB-05 | 잔존 코드 `VPLUS40.`→`ERPS202612.`·`@UseDataSource` system_id 일괄 치환 + 전후 건수 대조 + 빌드·기동 검증 | 6 | DB-03·DB-04·클론(Spring Boot 섹션) | 스트림② |
| DB-06 | HMP.config erp-h 설정값 목록화·erps26 전용 행 정의(H-04) | 3 | H-01 | 스트림③ HMP 공유 통제(①②와 병렬) |
| DB-07 | hmp 판 일치 방침(H-05) 합의·문서화(pin 판·판 올림 절차) | 1 | — | 스트림③ |
| DB-08 | HMP 쓰기 통제 절차(H-06) 문서화 — up/down 의무·ERP 행 변경 0 가드·승인 경로 | 1 | — | 스트림③ |
| DB-09 | erp-co·erp-common 이 기대하는 칼럼 추출 + serp 동명 표 5개 칼럼 대조(P-01·P-02) | 4 | C-01·C-03·DB-04 | 스트림④ 정합(②와 병렬 가능) |
| DB-10 | 동명 표 ERPS202612 재생성 DDL + 정합 차이 처리안(뷰/보강/보고서 분류) | 3 | DB-09 | 스트림④ |
| DB-11 | 잔존 코드가 부르는 VPLUS40 함수·시퀀스 목록화와 ERPS202612 재생성 범위 확정 | 2 | DB-04 | 스트림② |

합계 29h. 스트림①(DB 준비)·②(코드 조사·치환)·③(HMP 공유 통제)·④(정합)는 상호 병렬이며, 직렬 제약은 DB-05(치환)가 DB-03·DB-04 와 Spring Boot 클론 완료를 기다리는 것뿐이다.

## 5. serp DBMS → erps26(ERPS202612) 데이터 이관 계획

### 1. 전제와 범위

| 구분 | 내용 | 근거 |
|---|---|---|
| 원천 | serp Oracle(192.168.1.24). **읽기 전용 접근 미확보 — C-01 이 본 섹션 대부분의 선행 조건** | `erps26_추가수집정보.md` 3-3 |
| 원천 안전 통제 | 192.168.1.24 가 운영 DB 와 같은 인스턴스인지 미확인(C-02) → 확인 전까지 모든 접속은 읽기 전용 계정·SELECT 만, DML·DDL 금지 | 같은 문서 C-02 |
| 목표 | erp-h `app/src/main/resources/datasource.yml` local 프로필과 같은 SQL Server 서버·같은 데이터베이스(ERPH202611A)의 **신규 스키마 `ERPS202612`(가칭)** | D-02·D-03, datasource.yml 확인(2026-12-08) |
| 성격 | **개발용 1회성 이관**. 운영 전환(동결·병행·증분 동기화)은 미고려(D-04, C-10 보류) | D-04 |
| 제외 | 타 owner(COMET·GENE96·EHR·ORGDBADM·UMS·COVI_SMART4J) 객체·DB 링크 대상 전부(D-08, C-06 삭제됨) | D-08 |
| 개인정보 | 시험 데이터 사용 조건·마스킹 범위는 C-11 로 고객 확인 후 적용. 자격증명·개인정보는 산출물에 적지 않음 | C-11 |

### 2. 이관 범위 — serp owner 객체만(C-03 확보 후 확정)

객체 유형별 처리 원칙. 정확한 개수는 C-03(객체 목록) 추출 후 확정한다(아래 SP 188종 외 수치는 미확보).

| 객체 유형 | 처리 | 비고 |
|---|---|---|
| 표(Table) | 스키마 변환 + 데이터 적재 | 본 섹션의 주 대상 |
| 뷰(View) | 단순 뷰는 T-SQL 로 변환, 패키지 함수·DB링크 의존 뷰는 "재작성 대상"으로 분류해 프로그램 재작성 섹션으로 이관 | 분류 기준: 의존 객체 조회(DBA_DEPENDENCIES) |
| 시퀀스 | SQL Server `SEQUENCE` 객체로 재생성(현재값+여유분으로 시작값 설정) | 3절 참조 |
| **SP 188종·함수·패키지** | **데이터 이관 대상이 아니라 "재작성 대상"**이다. 권장안: T-SQL 포팅이 아니라 **애플리케이션 층(hmp-core/erp-h 패턴의 MyBatis 매퍼·서비스) 재구현**. 각 SP 가 어느 업무프로그램에서 호출되는지 매핑해 "프로그램 재작성" 섹션의 해당 프로그램 작업에 귀속시킨다. 어느 프로그램에도 안 잡히는 SP(배치성)는 C-08(DB JOB 목록)과 대조해 배치 이관 항목으로 분류 | C-04(원문)·C-08 필요. 예외적으로 순수 집계성 대형 SP 만 T-SQL 포팅 검토(검토 필요 프로그램 별도 보고서에 기재) |
| 트리거 | 원칙적으로 이관하지 않음. 로직은 응용층(서비스)으로 흡수하고, 흡수 불가 건은 별도 보고서에 기재 | hmp-core 패턴상 트리거 의존 지양(추측 — 플랫폼 규칙 문서로 확인 필요) |
| DB 링크·시노님 | 이관하지 않음(D-08). 참조하는 객체는 "재작성 대상" 분류 시 차단 표시 | D-08 |

### 3. 스키마 변환 기준

#### 3-1. Oracle → SQL Server 형 매핑(기본 기준표 — C-05 실측 후 칼럼 단위 확정)

| Oracle | SQL Server | 비고 |
|---|---|---|
| NUMBER(p,0), p≤9 / p≤18 / p>18 | INT / BIGINT / DECIMAL(p,0) | FK·코드 칼럼은 참조 칼럼과 동일형 유지 |
| NUMBER(p,s) | DECIMAL(p,s) | 금액·율 |
| NUMBER(정밀도 미지정) | DECIMAL(38,8) 등 실측 기반 결정 | SSMA 기본값 맹신 금지 — 실데이터 최대 자릿수 조사(C-05) |
| VARCHAR2(n) / CHAR(n) | NVARCHAR(n) / NCHAR(n) | 한글 바이트 수 차이를 NVARCHAR 로 흡수 |
| DATE | DATETIME2(0) | Oracle DATE 는 초 단위 시각 포함 |
| TIMESTAMP | DATETIME2(7) | |
| CLOB / BLOB / LONG / RAW | NVARCHAR(MAX) / VARBINARY(MAX) / NVARCHAR(MAX) / VARBINARY(n) | |

- 문자셋·NLS(C-05): serp DB 의 NLS_CHARACTERSET(KO16MSWIN949 인지 AL32UTF8 인지 — 미확인, 추측)을 확인하고, 목표는 NVARCHAR(유니코드) 통일로 흡수한다. 데이터베이스 collation 은 기존 ERPH202611A 의 것을 그대로 따른다(같은 DB 안 신규 스키마이므로 변경 불가·불필요).
- **날짜 칼럼이 VARCHAR 인 경우 처리 원칙**: ① 기본은 원형 유지(1회성 개발 이관에서 무리한 형 전환은 대조 검증을 어렵게 함) ② 단, 재작성 프로그램이 날짜형을 기대하게 재설계되는 칼럼은 "날짜형 전환 목록"을 만들어 DATETIME2 로 전환하고, 불량값(길이 미달·존재하지 않는 날짜)은 보정 규칙(NULL 화+원값 보존 칼럼)을 정한 뒤 전환한다 ③ 전환 여부는 칼럼 단위로 기록해 프로그램 재작성 섹션과 공유한다.
- 시퀀스 → IDENTITY 가 아니라 **SEQUENCE 권장**: IDENTITY 는 INSERT 패턴(명시 채번 후 INSERT)을 바꾸게 되어 재작성 범위를 키운다. 단 hmp-core/erp-h 의 표준 채번 방식이 따로 있으면 그것을 따른다(플랫폼 규칙 확인 필요 — 현재 미확인, 추측).

#### 3-2. 변환 도구 비교와 선택

| 방법 | 장점 | 단점 | 판정 |
|---|---|---|---|
| **SSMA for Oracle**(v10.5, 2026-02 공개 — v10.4 에서 SQL Server 2025 지원·PL/SQL→T-SQL Copilot GA. 요구: .NET 8.0+, Oracle Client 12.0+) | 스키마 변환 초안+데이터 이관 일괄, 형 매핑 보고서 자동 | 산출 DDL 명명·형이 우리 기준과 다를 수 있음, Oracle 접속 필요(C-01) | **권장(주 도구)** — 단 산출 DDL 은 그대로 쓰지 않고 3-1 기준으로 사람이 보정 후 확정 |
| bcp / BULK INSERT + CSV 추출 | 제어 쉬움, 재실행 쉬움 | LOB·인코딩·구분자 처리 번거로움 | 보조(SSMA 이관 실패 표의 대체 경로) |
| Linked Server + INSERT…SELECT | 설정 간단 | 대량 이관 느림, 암묵 형 변환 함정, 운영 의심 인스턴스(C-02)에 상시 연결 생김 | 비권장 |
| 자체 스크립트(Python/JDBC) | 임의 변환 로직 가능 | 전부 직접 작성 | 개인정보 재암호화(5절) 등 변환이 필요한 표에만 사용 |

### 4. 데이터 적재 절차 — 권장 파이프라인

```
① 추출(C-01 확보 후): 객체 목록·DDL·행수·NLS·칼럼 통계 추출 (C-03·C-05)
② 매핑 확정: 3-1 기준표를 칼럼 단위로 확정 → ERPS202612 DDL 작성(SSMA 초안 + 수동 보정)
③ 스키마 생성: ERPS202612 생성·권한 부여 (A-06 계정 확보 선행)
④ 시험 이관: 대표 표 2~3개(한글·LOB·날짜VARCHAR 포함)로 SSMA 왕복 검증
⑤ 본 이관: 표 단위 배치 실행(실패 표는 bcp 경로로 재시도), 이관 로그 기록
⑥ 검증: (a) 전 표 건수 대조(원천 COUNT vs 목표 COUNT 전수·자동) 
        (b) 표본 대조(주요 표 PK 표본 n건의 칼럼 단위 값 비교, 한글·날짜·NULL 집중)
        (c) 합계 대조(금액·수량 칼럼 SUM 비교)
⑦ 개인정보 처리: C-07(암호화 방식·키) 확인 → 복호화 후 hmp-core 방식으로 재암호화,
   C-11 마스킹 범위 적용. 이 단계만 자체 스크립트 사용
⑧ 첨부 이관: C-09(E:/vPlusData/samoocm_serp) 실물 복사 + serp 첨부 메타(TCOZ_ATFL)를
   hmp-core 첨부 체계로 변환 적재 — hmp-core 첨부 저장 방식(경로·메타 표)은
   플랫폼 문서로 확인 필요(doc_search 확신 낮음, 미확정)
```

검증(⑥)을 통과하지 못한 표는 "완료"로 치지 않고 원인(형 변환·문자셋·불량 데이터)별로 재이관한다.

### 5. erp-co 연계 표 처리(P-01·P-02) — 결정 절차

erp-co 는 `VPLUS40.TCOZ_USR_INFO`(49회)·`TCOZ_DEPT_INFO`(43회) 등을 읽고, serp 에도 동명 표 5개(`TCOA_COMCODE`·`TCOA_TRADE`·`TCOZ_ATFL`·`TCOZ_DEPT_INFO`·`TCOZ_USR_INFO`)가 있다.

1. **대조**: erp-co 코드가 기대하는 칼럼 구조(매퍼 기준)와 serp 동명 표 DDL(C-03)을 칼럼 단위로 대조한다(P-02).
2. **기본안(권장)**: 정합하면 `ERPS202612` 에 재생성하고 serp 데이터로 채운다 — erps26 은 VPLUS40 을 쓰지 않으므로(D-03) erp-co 가 읽을 표는 ERPS202612 에 있어야 한다.
3. **불일치 시**: 칼럼 차이 보고서를 작성해 사용자 결정을 받는다(erp-co 호환 뷰 제공 vs 적재 시 변환). 임의 결정 금지.
4. **연계**: 업무 스키마 지정 전환(P-03)은 매퍼 SQL 의 `VPLUS40.` 접두 치환과 `HMP.datasource` 별도 행 등록으로 해소된다(DBMS 구성 섹션 §2·§3 실측 — `HMP.datasource` 에는 스키마 지정 칼럼이 없고 스키마는 SQL 접두로만 결정됨). Spring Boot 클론 섹션의 기동 검증과 묶어 검증한다.

### 6. 선행 조건·차단 요소

| 구분 | C-01(읽기 전용 접근) **확보 전에도 가능** | C-01 확보 후에만 가능 |
|---|---|---|
| 할 수 있는 일 | 형 매핑 기준표 확정(3-1) · SSMA 설치·절차서 작성 · 검증 스크립트 골격 작성 · serp 소스의 SQL(iBatis/MyBatis 매퍼·JSP 내 쿼리)에서 표·칼럼 사용을 **추정**해 스키마 설계 초안 작성(단, 추정임을 명시하고 C-03 확보 후 전수 대조 필수 — 소스에 안 나오는 칼럼·제약·시퀀스 현재값은 추정 불가) | 객체 목록·DDL·행수·NLS 실측(C-03·C-05) · SP 원문 확보(C-04) · 시험·본 이관(④~⑥) · 암호화 칼럼 실측 |
| 차단 요소 | — | C-01 미확보(고객·사용자), C-02 미확인(이관 전 안전 통제 확정 불가), A-06 미확보(ERPS202612 생성 불가), C-07 키 미확보(개인정보 표 이관 보류), C-09 접근 미확보(첨부 이관 보류) |

### 7. 작업 분해 — 작업 ID·예상 요소시간·병렬 스트림

4절 파이프라인 ①~⑧과 6절 전/후 구분을 실행 작업으로 분해한다. 예상 요소시간은 개발자 1인+AI 지원 기준이며, 수치가 미확보인 항목(표 개수·행수)은 C-03·C-05 실측 후 재산정한다(현재 수치는 추정임을 명시).

#### 7-1. 스트림 A — C-01(읽기 전용 접근) 확보 전 착수 가능 (전부 상호 병렬)

| ID | 작업 | 예상(h) | 선행 | 병렬 메모 |
|---|---|---|---|---|
| MG-01 | 형 매핑 기준표 확정 — 3-1 기준표를 칼럼 판정 규칙 문서로 확정(NUMBER 정밀도·날짜VARCHAR·시퀀스 원칙 포함) | 4 | — | A 스트림 내 전부 병렬. MG-08 의 선행 |
| MG-02 | SSMA 설치·이관 절차서 작성 — SSMA v10.5+.NET 8+Oracle Client 구성, 시험 프로젝트 템플릿·bcp 대체 경로 절차 포함 | 4 | — | MG-01 과 병렬 |
| MG-03 | 검증 스크립트 골격 작성 — 건수 전수 대조·PK 표본 칼럼 대조·금액/수량 SUM 대조 자동화(원천/목표 접속부는 치환자) | 6 | — | MG-01·MG-02 와 병렬 |
| MG-04 | serp 소스 기반 스키마 설계 초안 — iBatis/MyBatis 매퍼·JSP 쿼리에서 표·칼럼 사용 추정(추정 명시, C-03 확보 후 전수 대조 전제) | 12 | — | 가장 긴 A 작업. 서브에이전트 분할(업무영역별) 가능 |
| MG-05 | ERPS202612 스키마 생성·권한 부여 | 1 | A-06 | A-06 확보 즉시. 다른 A 작업과 병렬. 4장 DB-01·DB-02 와 같은 작업 — 실행은 1회(4장 절차 준수), 여기선 이관 선행 조건으로만 추적 |
| MG-06 | erp-co 연계 표 대조 준비 — erp-co 매퍼가 기대하는 `TCOZ_USR_INFO` 등 5개 표 칼럼 구조 추출(P-02 전반부) | 4 | — | erp-h 저장소만으로 수행 가능 |

스트림 A 소계 **31h** — 전 작업 병렬 가능하므로 C-01 대기 기간에 소화한다.

#### 7-2. 스트림 B — C-01 확보 후 (주 경로 직렬 + 분기 병렬)

| ID | 작업 | 예상(h) | 선행 | 병렬 메모 |
|---|---|---|---|---|
| MG-07 | 원천 실측 추출 — 객체 목록·DDL·행수·NLS·칼럼 통계(C-03·C-05), MG-04 초안과 전수 대조 | 6 | C-01, MG-04 | B 스트림 시작점. C-02 확인 전 SELECT 만 |
| MG-08 | 칼럼 단위 매핑 확정 + ERPS202612 DDL 작성 — SSMA 초안 산출 후 3-1 기준으로 수동 보정 | 16 | MG-01, MG-02, MG-07 | 주 경로. 표 개수 실측 후 재산정 |
| MG-09 | SP·뷰·트리거 분류 — SP 188종을 호출 프로그램에 귀속, 배치성 SP 는 C-08 대조, 흡수 불가 건 별도 보고서 | 12 | MG-07, C-04 | **MG-08 과 병렬**(산출물이 프로그램 재작성 섹션으로 감) |
| MG-10 | 시험 이관 — 대표 표 2~3개(한글·LOB·날짜VARCHAR 포함) SSMA 왕복 검증 | 6 | MG-05, MG-08 | 주 경로 |
| MG-11 | 본 이관 — 표 단위 배치, 실패 표 bcp 재시도, 이관 로그 기록 | 12 | MG-10 | 주 경로. 행수 실측 후 재산정 |
| MG-12 | 이관 검증 — 건수 전수·표본·합계 대조 실행, 미통과 표 원인별 재이관 | 8 | MG-03, MG-11 | 주 경로 종점 |
| MG-13 | 개인정보 처리 — C-07 복호화→hmp-core 방식 재암호화, C-11 마스킹 적용(자체 스크립트) | 10 | MG-11, C-07, C-11 | **MG-12 와 병렬**(대상 표 한정) |
| MG-14 | 첨부 이관 — C-09 실물 복사 + `TCOZ_ATFL` 메타를 hmp-core 첨부 체계로 변환 적재(저장 방식은 플랫폼 문서 확인 선행) | 10 | MG-11, C-09 | **MG-12·MG-13 과 병렬** |
| MG-15 | erp-co 연계 표 확정·적재 — serp DDL 과 칼럼 대조(P-02), 정합 시 적재·불일치 시 결정 보고서(P-01) | 6 | MG-06, MG-07 | MG-08 과 병렬 착수 가능(대조는 DDL 만 필요) |
| MG-16 | 시퀀스 재생성 — 현재값+여유분 시작값으로 SQL Server SEQUENCE 생성 | 2 | MG-05, MG-07 | 소형, 아무 때나 병렬 |

스트림 B 소계 **88h**, 전체 합계 **119h**.

#### 7-3. 임계 경로와 병렬 효과

- **임계 경로**: C-01 → MG-07 → MG-08 → MG-10 → MG-11 → MG-12 = **48h**. 나머지 71h(스트림 A 31h + MG-09·MG-13~MG-16 40h)는 전부 임계 경로와 병렬 소화 가능 — 2인(또는 1인+서브에이전트 병렬 스트림) 체제면 달력 기간은 임계 경로 48h 에 수렴한다.
- **차단 대기 중 진행 원칙**: C-01 미확보 동안 스트림 A 를 소진하고, C-07·C-09·C-11 미확보 시 MG-13·MG-14 만 보류하며 MG-12 까지의 주 경로는 멈추지 않는다(6절 차단 요소와 일치).
- 예상시간 근거: SP 188종(`erps26_추가수집정보.md` C-04)·동명 표 5개(P-02) 외 표 개수·행수는 미실측이므로 MG-08·MG-11 은 C-03·C-05 확보 시점에 재산정한다.

> 근거 문서: `D:\root\docs\DEV\vsc_workspaces\hmp202061112-hmpcoms\hmp20261116A\works\2026\202612\20261207\serp\erps26_추가수집정보.md`(C-01~C-11·P-01~P-03·D-02~D-08), erp-h `app/src/main/resources/datasource.yml`(local 프로필 — SQL Server·ERPH202611A 확인, 2026-12-08). SSMA 상태 출처: [SSMA v10.5 공지](https://techcommunity.microsoft.com/blog/microsoftdatamigration/release-announcement-of-sql-server-migration-assistant-ssma-v10-5/4494636) · [SSMA v10.4 공지](https://techcommunity.microsoft.com/blog/microsoftdatamigration/release-announcement-of-sql-server-migration-assistant-ssma-v10-4/4469378) · [다운로드](https://www.microsoft.com/en-us/download/details.aspx?id=54258)

## 6. serp 업무프로그램 315개 재작성 계획

### 0. 작업 ID 체계 — RW-* (ID 충돌 해소)

이 계획서에서 **P-01~P-03 은 erps26_추가수집정보.md §4 의 검토항목**(P-01 erp-co 업무 표 배치 · P-02 serp/erp-h 동명 표 5개 칼럼 정합 · P-03 업무 스키마 지정 방식 전환)만을 뜻하며, 4장(DBMS 구성)·5장(데이터 이관)의 용법과 동일하다. 본 장의 자체 실행 작업은 수집항목 접두(A/H/C/M/R/W/G/P)와 겹치지 않는 **RW-**(ReWrite) 접두를 쓴다. 이전 초안이 같은 P-* 표기를 다른 뜻으로 재사용하던 것을 아래와 같이 개명했으므로, 다른 장이 본 장 작업을 참조할 때는 신 ID 를 쓴다.

| 구 표기(폐기) | 신 ID | 내용 |
|---|---|---|
| (구 S3) P-01 | **RW-01** | 파일럿 2건(조회형·입력형) 전체 사이클 통과 |
| (구 S3) P-02 | **RW-02** | 인터페이스 의존 「프로그램 × 인터페이스」 매트릭스(315 전수) |
| (구 S3) P-03 | **RW-03** | 시스템 탭 25종 hmp-core 대체 gap 판정 |
| (구 S3) P-04 | **RW-04** | 기자재관리 equa 2종 재작성 |
| (구 S3) P-05 | **RW-05** | 공통 탭 ↔ 인사 탭 중복 쌍 통합 설계 확정 |
| (구 S3) P-34 — **어느 문서에도 정의 없음(오타)** | **RW-06** | 귀향여비 빈 항목 현업 확인·확정 |

근거: erps26_추가수집정보.md §4(P-01~P-03 정의, 해당 파일 129~131행) · serp 폴더 전수 검색 결과 P-04·P-05·P-34 정의 부재(검색으로 확인).

### 1. 재작성 원칙 — serp(JSP+IBSheet7+OZ) → hmp-core/platform 방식

serp 업무프로그램은 라이브러리·의존성이 현행 플랫폼과 다르므로 포팅이 아니라 **재작성**한다. 재작성은 팀 컨버전 절차 정본을 따른다.

- **절차 정본**: hmp `feature-dev-process/docs/rules/CONV-PROCESS.md` — 단, 2026-12-07 확정 개발절차(erp `docs/design/projects/fwcompare/30-개발절차-정본.md` · 단계표 `feature-dev-process/tools/dev_flow_stages.json` · 요약 `feature-dev-process/docs/rules/DEV-FLOW-20261125.md`, 근거 레코드 DEV-FLOW-20261125)가 단계 서술보다 우선한다.
- **단계별 skill**(erp-h `.github/instructions-project/conversion.instructions.md`): AS-IS 전수 분석(conv-asis-survey) → 작업기준서(conv-work-basis) → 화면 컨버전(conv-screen) → 검증(conv-verify) → 실패 원인 되먹임(conv-rule-feedback).
- **1프로그램 단위 표준 사이클**(hmp `docs/product/feature-guide/concepts/C11-개발-컨버전-프로세스.md` · `feature-dev-process/docs/rules/DEV-METHOD-TYPES.md` 의 S1~S4 고리):
  1. **S1 설계서**: 프로그램(화면)마다 설계서 1건. AS-IS(serp JSP·Controller·쿼리)와 반복 대조해 화면 Field·Column·버튼·로직(이벤트·검증·계산·SP·쿼리 호출·저장 흐름)까지 칸마다 근거를 채우고 미인정 차이 0 까지 대조. 코드보다 먼저 작성.
  2. **S2 작업기준서**: 화면별 문서가 아니라 공통 1개(`feature-dev-process/docs/rules/WORK-BASIS-COMMON.md`) + TO-BE 지침 TB-J·TB-P(hmp `core/src/main/resources/ai-context/rules/java.md`·`pagedef.md`).
  3. **S3 설계서대로 생성**: 변환기 렌더링(`// design:` 도장) · 화면 정의·메뉴·프로그램·권한·다국어 생성 · 화면 손변환은 관문이 거절(erp-h `docs/vibe/VIBE-CODING.md`).
  4. **S4 검토·검증**: 생성물↔설계서 재대조 차이 0 · 화면 완료 판정은 독립 검증 자리의 브라우저 walk ①~⑩ 통과뿐(성공 메시지·API 200·로그로 판정 금지).
- **기술 치환 규칙**: JSP → 화면 엔진(React 표준) 페이지 정의, IBSheet7 그리드 → GridPanel/Column 등 HMP 컴포넌트(정본 296종, hmp_list_components), DEXT5 업로드 → FilePanel/FileUploadButton, OZ 호출 → hmp-core 리포트(ReportViewer/ReportButton, 리포트 섹션 D-07 참조), Oracle 쿼리 → 확정 DBMS(SQL Server) 매퍼. CDN 금지 · 예/아니오 Y/N(conversion.instructions.md).
- **등록·권한**: 각 프로그램은 생성 시 메뉴·프로그램·권한(서비스·role) 등록을 사이클 안에 포함하고, erpadmin 을 owner 로 하여 erpadmin 으로 로그인 시험 후 사용자 지정한다(D-05). 등록 방식 상세는 M-01·M-02 수집 결과를 따른다.
- **개인정보 칼럼**(pera·pay 등): serp 암호화 방식(C-07) 확인 후 hmp-core 방식으로 재암호화. 자격증명·개인정보는 산출물에 적지 않는다.

파일럿으로 조회형·입력(신청·승인)형 각 1개를 먼저 전체 사이클로 통과시켜 사이클·공수 단가를 확정한 뒤 묶음을 병렬 전개한다(RW-01).

### 2. 묶음 설계 — 모듈 코드 단위 27개 묶음 · 6개 병렬 스트림

serp메뉴트리.md 의 315개(화면 314 + 빈 항목 1)를 모듈 코드(URL 1단) 단위로 묶는다. 같은 묶음은 같은 표·공통 패턴을 공유해 순차가 유리하고, 묶음 간은 업무 표가 달라 병렬 가능하다.

| 스트림 | 묶음(모듈 코드 · 프로그램 수) | 난이도 | 비고 |
|---|---|---|---|
| ST1 공통·시스템 | coma 9 · comb 9 · come/comg/comh 12 · equa 2 · 시스템 탭 대체판정 23 | 하~중 | 개인용 셀프서비스 화면 중심 |
| ST2 경비 | expa 7 · expb 8 · expd 7 · expf/expg/exph 3 · expi 9 | 중 | 전표 발행(더존 연계 의심) 포함 |
| ST3 인사 A | pera 16 · perb 12(+외부포털 3 보류) · perc 23 | 중~상 | 개인정보 암호화(C-07) 관련 |
| ST4 인사 B | perd 28 · pay 7 · gam 31(+빈 1) · pere 6 | 상 | 고과·급여 로직 복잡 |
| ST5 인력/영업·프로젝트 | prjm/prjl/eisc/eisd 11 · prja/cmsa/cmsb/cmsc 13 · prjc 9 · eisa 5 · prje 4 · prjf 7(+고객센터 4 보류) · prjb 2 | 중~상 | 실행 Simulation·정산 복잡 |
| ST6 안전보건 | qsea/qseb 14 · qsec 9 · qsed 9 · qsee 10 · qsef 2 | 중 | 양식(일지·보고서)형 다수, 리포트 의존 높음 |

- **시스템 탭(25개)의 hmp-core 대체 분류**: 기초정보관리 ccd 6종(시스템·인사·프로젝트·epass 공통코드, 조직도, 거래처)·usr/usrMng·권한관리 6종(auth)·권한이력 6종·시스템관리 4종(mnu 메뉴·도움말·aprvLog 결재진행로그·errorLog)은 hmp-core 의 공통코드·사용자·권한·메뉴 관리 및 결재 연동 운영 화면과 기능이 겹친다. 재작성하지 않고 hmp-core 기능 대체를 1차 가정으로 하고 RW-03 에서 차이(gap)만 판정한다. 근거: erp-h 공통·시스템 화면 지도 `docs/work/common-admin/dev-guide/SCREENS-COMMON.md`(공통 57화면) · `docs/work/common-admin/S3-B5.md`(co aprvLog ↔ hmp gw-approval-list 병치 선례). 기자재관리 equa 2종만 업무프로그램으로 재작성한다(RW-04). epassComCodeMng 는 epass 외부 연계 여부에 따라 보고서 후보.
- **공통 탭 ↔ 인사 탭 중복 쌍**: 휴가원작성(coma/cma100 ↔ perc/perc100), 잔업신청(cma020 ↔ perc210), 근로관리 6종(comh ↔ perc500번대), 개인별 근태/고과/급여 조회(comb ↔ perc150·perd300·payc200) 등 "개인용 ↔ 관리자용" 쌍이 다수다. 재작성 시 화면 1벌 + 권한(role)·데이터 범위 분리로 통합할 수 있는지 RW-05 에서 묶음 착수 전에 설계 확정한다(통합 시 재작성 수량 감소).
- **예상 공수 단가**(개발자 1인+AI 지원, 파일럿으로 보정): 조회형 3h · 표준 CRUD/신청형 5h · 복잡 로직(고과·급여·실행정산·Simulation) 7~8h. 묶음별 예상시간은 「프로그램 수 × 단가」로 산정했고 근거는 §7 작업표의 병렬 메모에 적었다. 총계 약 1,600h(공통 작업 포함) — 단일 직렬이면 약 200일이므로 6개 스트림 병렬 전개를 전제로 한다.

### 3. 인터페이스 의존 프로그램 처리 (D-06 · W-01~W-03 · W-09)

serp 당시 인터페이스(결재·더존 ERP10 API·문자/메일 발송)는 접속 불가이므로 hmp-core 기능으로 대체하고, 없으면 향후 개발로 분류한다.

- **식별 방법(RW-02)**: AS-IS 기준판(W-07 확정 커밋)의 serp 소스를 기계 검색해 「프로그램 × 인터페이스」 매트릭스를 만든다. 검색 표지는 serp 개발참고 탭이 알려주는 연동 지점 그대로 — 결재(결재선·Approval 호출), 더존 ERP10(dzErp10 API 계열), 문자·메일(삼우씨엠 sendMsg/sendEmail·암호화 encrypt), NICE 본인인증(제외 D-08). 315개 전수에 대해 의존 없음/있음·종류를 확정한다.
- **hmp-core 매핑**:
  - 결재 → hmp-core 내부 결재(feature-approval · 헤더 결재함, `HMP.approval`). 근거: erp-h `docs/work/common-admin/dev-guide/auth-def/approval.md`(11/09 확정 C-9 — HMP 내부 결재 사용). 신청→접수/승인 패턴(coma 등록신청 9종, gam* 접수/승인, expa104 업무추진비 승인, expi 심사신청, perc 잔업신청, pere300 교육신청 승인 등)이 주 대상. W-01 로 지원 범위(결재선 유형·대결·회수) 확인.
  - 문자·메일 → feature-messaging(메일·SMS·알림톡 템플릿 `HMP.msg_template`·채널·발송 이력). 근거: erp-h `docs/work/common-admin/dev-guide/SCREENS-COMMON.md` msg-template 항. 대외공문 발송(gami100), 제증명·채용 통보류가 후보. W-03 으로 지원 범위 확인.
  - 더존 ERP10(회계 전표) → **대응하는 hmp-core 기능을 팀 문서에서 확인하지 못함(doc_search 확신 낮음)**. 전표 발행·배분 화면(expa130 잔업교통비 전표발행, expf130 공통 경비 배분)은 W-02 질의 결과로 결정: 기능이 있으면 대체, 없으면 「전표 연계부 제거 + 내부 데이터 확정까지 재작성, 연계는 W-09 향후 개발 목록 등록」.
- **처리 절차**: 매트릭스의 각 프로그램을 ① hmp-core 대체 가능(해당 묶음에서 즉시 재작성) ② 연계부 분리 가능(연계 제외 재작성 + W-09 등록) ③ 연계가 본질이어서 분리 불가(4절 별도 보고서 대상) 셋으로 분류하고, W-09 향후 개발 목록을 산출물로 남긴다.

### 4. 재작성 곤란·검토 필요 프로그램 — 별도 보고서

- **선정 기준**: ① 외부(비로그인) 사용자 포털(W-06) ② 미이관 외부 연계·타 owner 데이터 의존(D-08, C-03·C-04 로 확인) ③ hmp-core 미지원 기능(W-01~W-03·R-01 결과) ④ 로직 복잡(다단계 계산·SP 의존 — C-04 SP 188종 대조) ⑤ AS-IS 불명(화면 주소 없음·소스/운영 불일치).
- **보고서 양식**(프로그램 1건 1행): 프로그램(메뉴 경로·URL) | 사유(위 분류 ①~⑤) | 대안(hmp-core 대체 / 연계 제외 재작성 / 향후 개발 / 미탑재) | 결정 요청 사항 | 근거(소스 경로·수집항목 ID).
- **현 시점 후보**(serp메뉴트리.md 근거, 최종 확정은 RW-02·C-03 이후):

| 후보 | 사유 | 근거 |
|---|---|---|
| 입사지원 3종 `/per/contact/recruit100·200·300` | 외부 지원자 포털 성격(①) — 이식 여부 W-06 | 채용관리 트리 |
| 협력회사 고객센터 게시판 4종 `prjf500~530` | 협력회사 대상 외부 포털 성격(①) + hmp-core 게시판 대체 검토 | 프로젝트 트리 |
| 협력회사신청관리 `prjf735` | 외부 신청 접수 경로 여부 확인 필요(①) | 프로젝트 트리 |
| 급여 7종(paya300 급여작업 결과 **일괄 등록**, payd100 급여관리(BSH) 등) | 급여 계산 원천이 serp 외부(미이관 owner, 예: EHR)일 가능성(②) — 추측이며 C-03·C-04 로 확인 | 급여관리 트리 · D-08 |
| Happy Point 5종(gamh) + epass공통코드 `ccd/epassComCodeMng` | epass 연계 의심(②) — 추측 | 시스템 트리의 epass 코드 존재 |
| 전표 발행·배분(expa130·expf130) | 더존 전표 연계 의심(③) — W-02 결과 대기 | 경비 트리 · D-06 |
| 대외공문 발송·접수 4종(gami1xx·2xx) | 메일/문자 발송 의존(③) — W-03 결과 대기 | 복리후생 트리 |
| 실행 Simulation `cmsa100` · 실행정산 출력 `cmsc100rep` | 계산 로직 복잡 + 리포트 결합(④) | 프로젝트 트리 |
| 고과확정·고과조정(perd180·perd1b0·perd470·perd480) | SP 의존 가능성(④) — C-04 대조 필요(추측) | 평가관리 트리 |
| 회사직인등록 `pera900` · 인사카드 출력 `pera150` | 직인 이미지 합성·리포트 결합(④) | 인력운영 트리 |
| 귀향여비(빈 항목) | AS-IS 불명(⑤) — 5절 RW-06 | 트리 특이 항목 |

### 5. 특이 항목·제외 대상

- **복리후생 > 귀향여비**: 화면 주소 없는 빈 항목 1건(serp메뉴트리.md 4절). 경비 탭 주재비의 「주재비 신청(숙소/귀향여비) expi130 · 귀향여비신청 현황 expi210」과 같은 업무를 가리키는 자리표시일 가능성이 있다(추측). **RW-06**(이전 판의 P-34 는 어느 문서에도 정의 없는 오기였음)에서 현업 확인(M-06 경로) 후 ① 기존 expi 화면으로 메뉴만 연결 ② 미탑재 중 하나로 확정하고, 확정 전에는 재작성 수량(화면 314)에 넣지 않는다.
- **제외 대상 55개**(개발참고 탭 54 + 시스템 샘플 1)는 개발 안내·샘플·PDF·외부 링크로서 **erps26 에 탑재하지 않는다**. 단, 개발참고 탭의 더존ERP10·삼우씨엠·OZ 가이드 화면은 3절 인터페이스 식별의 검색 표지 참고 자료로만 쓴다.

### 6. 진행·검증 규칙

- 묶음 내 순차, 묶음 간 병렬(스트림 ST1~ST6). 모든 묶음은 파일럿(RW-01)·클론 기동·업무 스키마 이관(타 섹션, 수집항목 P-01~P-03 결과 반영)·해당 인터페이스 판정(RW-02) 이후 착수.
- 완료 판정은 묶음 단위가 아니라 **프로그램 단위**: 설계서 대조 차이 0 + 브라우저 walk 통과 + erpadmin 메뉴·권한 등록 확인까지를 1건 완료로 센다. 진행 대장(프로그램 315행)으로 분모를 고정하고 잔여 0 까지 소진한다.

### 7. 작업 목록·예상 요소시간 (RW-*)

본 재작성 스트림(RW-11~RW-16)의 시간은 2절 단가×프로그램 수에 설계서·검증·메뉴 등록을 포함한 값이며, 파일럿(RW-01) 결과로 보정한다. RW-09·RW-10 은 결번(예비)이다.

| ID | 작업 | 예상(h) | 선행 | 병렬 메모 |
|---|---|---:|---|---|
| RW-01 | 파일럿 2건(조회형·입력형) 전체 사이클 통과 및 공수 단가 확정 | 24 | W-07 | 구 S3 P-01 개명. 모든 스트림(RW-11~RW-16)의 공통 선행. 조회 3h+신청 5h 재작성에 사이클 정비·단가 보정 포함 |
| RW-02 | 인터페이스 의존 「프로그램 × 인터페이스」 매트릭스 작성(315 전수 기계 검색) | 12 | W-07 | 구 S3 P-02 개명. RW-01 과 병렬 가능. 결재·dzErp10·sendMsg/sendEmail·NICE 표지 검색 |
| RW-03 | 시스템 탭 25종 hmp-core 대체 gap 판정 | 16 | — | 구 S3 P-03 개명. RW-01·RW-02 와 병렬. ST1(RW-11) 착수 전 완료 |
| RW-04 | 기자재관리 equa 2종 재작성 | 10 | RW-01 · RW-03 | 구 S3 P-04 개명. ST1 스트림 내 수행(2종 × 5h) |
| RW-05 | 공통 탭 ↔ 인사 탭 중복 쌍 통합 설계 확정(화면 1벌 + role/데이터 범위 분리) | 8 | RW-01 | 구 S3 P-05 개명. ST1·ST3·ST4 착수 전 완료 — 통합 확정 시 재작성 수량 감소 |
| RW-06 | 귀향여비 빈 항목 현업 확인·확정(expi 메뉴 연결 또는 미탑재) | 2 | M-06 | 구 S3 P-34(미정의 오기) 교정. 다른 작업과 완전 병렬, ST4(gam) 완료 판정 전까지만 확정 |
| RW-07 | 재작성 곤란·검토 필요 프로그램 별도 보고서 작성 | 12 | RW-02 · C-03 · C-04 · W-01 · W-02 · W-03 · W-06 | 4절 후보 12행 검증·확정. 수집 질의 회신 도착분부터 점증 작성 가능 |
| RW-08 | W-09 향후 개발 목록(연계부 분리 프로그램) 산출 | 4 | RW-02 · RW-07 | RW-07 과 같은 스트림에서 연속 수행 |
| RW-11 | ST1 공통·시스템 스트림 재작성(coma 9·comb 9·come/comg/comh 12, 30개) | 120 | RW-01 · RW-02 · RW-03 · RW-05 | ST2~ST6 과 병렬. 30개 × 평균 4h(하~중). equa 2종은 RW-04 로 별도 계상 |
| RW-12 | ST2 경비 스트림 재작성(expa·expb·expd·expf/expg/exph·expi, 34개) | 170 | RW-01 · RW-02 · W-02 | 타 스트림과 병렬. 34개 × 평균 5h. 전표 발행 2종은 W-02 판정 결과에 따라 범위 조정 |
| RW-13 | ST3 인사 A 스트림 재작성(pera 16·perb 12·perc 23, 51개) | 280 | RW-01 · RW-02 · RW-05 · C-07 | 타 스트림과 병렬. 51개 × 평균 5.5h. 개인정보 재암호화(C-07) 확인 선행. 외부포털 3종 보류분 제외 |
| RW-14 | ST4 인사 B 스트림 재작성(perd 28·pay 7·gam 31·pere 6, 72개) | 470 | RW-01 · RW-02 · RW-05 · C-04 · C-07 | 타 스트림과 병렬. 72개 × 평균 6.5h(고과·급여 복잡 로직 비중 높음). SP 188종 대조(C-04) 선행 |
| RW-15 | ST5 인력/영업·프로젝트 스트림 재작성(prj*·cms*·eis*, 51개) | 305 | RW-01 · RW-02 | 타 스트림과 병렬. 51개 × 평균 6h(실행 Simulation·정산 복잡). 고객센터 4종 보류분 제외 |
| RW-16 | ST6 안전보건 스트림 재작성(qsea~qsef, 44개) | 220 | RW-01 · RW-02 | 타 스트림과 병렬. 44개 × 평균 5h. 리포트 의존 높음 — D-07 리포트 섹션 산출물 선행 권장 |

소계 **1653h**.

## 7. 오즈리포트 → hmp-core 리포트 컨버전 계획

serp 의 모든 출력물은 OZ 서버(`application.yml` 의 `spring.ozcfg.urldPath`)가 ozr 을 렌더링하는 구조다. erps26 은 D-07 에 따라 **OZ 서버를 사용하지 않고 hmp-core 리포트만 사용**한다. serp 의 OZ 호출 기반 구성요소(`MainController.page_Ozviewer`, `WEB-INF/jsp/include/ozviewer.jsp`, `ozcfg` 설정)는 erps26 에 가져오지 않는다.

### 1. 전환 목표 형식 — hmp-core `.report.html`

erp-h 에 ozr→hmp-core 리포트 전환 전례가 이미 있어, 그 산출물을 표준으로 삼는다.

| 요소 | 내용 | 근거 |
|---|---|---|
| 템플릿 파일 | `src/main/resources/report/<ID>.report.html` (양식형은 `document/`) | `d:\root\docs\DEV\vsc_workspaces\hmp202061112-herp\products-erp-h\app\src\main\resources\report\CM_DAY_WRK_LOG.report.html` |
| 메타 블록 | `<script type="application/hmp-report+yaml">` — reportId·kind·name·category·access(service/level)·datasource(systemId/datasourceId)·page(size/orientation/margin)·params·output(filename/formats=[pdf]) | 같은 파일 1~19행. 헤더 주석에 「원천 dayWrkLog.ozr」 명시 — **ozr 원천 추적 주석을 erps26 에서도 의무화** |
| 데이터셋 | `<script type="application/hmp-report-ref">` 가 전용 ReportService 메서드를 참조(`data-ref="service:...ReportService#header"` + `data-args`) | 같은 파일 21~39행 |
| 본문 | Thymeleaf(`th:text`) HTML + `@page` CSS(머리말·쪽번호·인쇄 스타일) | 같은 파일 41행~ |
| 화면 호출 | `app.report('REPORT_ID', { 파라미터 }, { title })` | `app\src\main\resources\pages\cs\ltrmDefect.js:240` |
| 빌드 등록 | 모듈 리소스 패턴에 `report/*.report.html`·`document/*.report.html` 포함 | `gradle\erp-modules.gradle` 50~51·95~96행 |

hmp 플랫폼 가이드 검색에서는 리포트 전용 작성 가이드를 찾지 못했다(`hmplus/platform-hmp` `docs/reference/feature-map.md` 에 Excel/리포트 분류와 ReportViewer 컴포넌트 언급만 확인 — 확신 낮음). 따라서 **R-01(hmp-core 리포트 지원 범위: 반복·그룹·서브리포트·이미지·PDF·메일 첨부)은 플랫폼 담당 확인이 선행**이며, 그전까지는 erp-h 실물 산출물(CM_/CS_ 리포트 23종)을 작성 표준으로 삼는다.

### 2. 전환 파이프라인 (D-07 그대로)

| 단계 | 작업 | 산출물 |
|---|---|---|
| P1 쿼리 추출 | ozr 이 가리키는 odi 파일(`WEB-INF/oz`)에서 쿼리 원문 추출(R-06). ozr↔odi 연결 목록 작성 | ozr↔odi↔쿼리 대응표(318건 전수) |
| P2 방언 재작성 | Oracle SQL → **MSSQL(D-02: SQL Server, DB=ERPH202611A·업무 스키마 ERPS202612)** 방언 재작성. serp DB 이관으로 표 구조가 확정된 뒤 수행(수집 R-06 비고와 동일) | 전환 단위별 MSSQL 쿼리 + ReportService 메서드 |
| P3 표시 구성 | 1차: ozr 파일 판독(R-07 — 판독 도구·형식 확인이 선행, **판독 가능 여부는 현재 미확인**) | 리포트별 레이아웃 명세 |
| P4 화면 확인 | 판독으로 부족하면 Aside 브라우저로 serp 화면(9070) 실행해 실제 출력 확인(R-02·R-08). **조회·출력만, 저장 동작 금지**(C-02 확인 전 운영 DB 동일 가정) | 출력물 캡처(AS-IS 대조 기준 자료 겸용) |
| P5 전환 불가 처리 | 판독·화면 확인 모두 불가하면 별도 리포트 작성 대상 목록(R-09)에 등재 | 별도 리포트 대상 목록 |
| P6 템플릿 작성 | `.report.html` 작성(메타+ref+본문) + ReportService 구현 + 모듈 리소스 등록 + 리포트 access 권한(erpadmin owner 전제) | 전환 단위별 `.report.html`·Service |
| P7 검증 | 동일 조건으로 AS-IS 출력물(P4 캡처)과 TO-BE PDF 대조 후 완료 처리 | 단위별 대조 결과 기록 |

### 3. 수량 정리

근거: `D:\root\docs\DEV\vsc_workspaces\hmp202061112-hmpcoms\hmp20261116A\works\2026\202612\20261207\serp\jsp오즈리포트관계.md`

| 구분 | 수량 | 처리 |
|---|---:|---|
| 대상 ozr(물리 파일) | **318** | 전환 대상. 호출 파일 79개(JSP 78 + `per.lib.js` 1) |
| ├ 직접 확정 분 | 210 | 경로가 문자열로 확정(변수 조합 확정 포함) |
| └ `pinb5xx` 패턴 조합 | 108 | `pera230`·`pera240` 의 `pinb510~554`+상여구분 조합. **R-03(SYSCOD2T 구분 0038 코드 목록, serp DB·C-01 선행)으로 실사용분 확정** 후 전환 — 코드에 없는 조합은 고아로 재분류 |
| 고아 ozr | 43 | **전환 제외 확정**(두 가지 독립 방식으로 호출 없음 재확인됨). 제외 목록을 계획서에 고정해 두고 전환하지 않는다 |
| 제외 대상 ozr(개발참고) | 5 | 전환 제외(메뉴 자체가 제외 대상) |
| 오류 3건 | 3 | `expf101_1`·`expf101_2`·`qsee750` — 호출은 있으나 파일 없음. **R-04(운영 서버 존재 확인)** 후: 있으면 대상 편입, 끝내 없으면 별도 리포트 대상(R-09) 또는 호출 제거 |

**전환 단위(리포트 템플릿) 수 추정 — 추측(근거 있는 추정이며 RP-05 에서 확정)**: 물리 ozr 318 ≠ 템플릿 수. ① 같은 ozr 을 여러 JSP 가 공유(`gamf200_1` 4곳, `insa210`·`insb210` 각 3곳, `payb100_1~3` 2곳, `pera230/240`·`pera300/310Dtl`·`prje100/500Dtl`·`prja100/150Dtl` 쌍 등)해도 템플릿은 1개다. ② 변형 계열은 파라미터화로 통합 가능: `pinb5xx` 계열 148개(급여·상여명세서 버전×사원구분×상여구분) → 수 개의 파라미터 템플릿, `pinc200_design(…)` 증명서 10종 → 1~2개, `payb300_*` 15개(3그룹×5) → 약 3개, `payb100_*` 6개 → 1~2개, cms `_mng` 쌍 통합 등. 이를 반영한 **전환 단위 추정 약 140~160개**(계획 수치는 150으로 둔다). hmp-core 리포트가 조건 분기·파라미터 렌더링을 지원하는 범위(R-01)에 따라 달라지므로 RP-05 그룹핑 설계에서 확정한다.

### 4. 호출부 전환 규칙

serp 호출 사슬(JSP 가 `rptName`·`odiName`·`odiArgs`·`formArgs` 조립 → `gfnOpenFormOzWindow`(iframe)·`gfnOpenOzWindow`(팝업)·`gfnOpenLayerOzWindow`(레이어)·모듈 공통 `prjfnSetPrint`·`perfnSetPrint`·`perfnSetRptGoga` → POST `/ozViewer`)을 다음 규칙으로 바꾼다.

- **치환 규칙**: ozr 경로+odiArgs → `app.report(reportId, params, { title })` 1회 호출. odiArgs 의 인자 이름·순서를 리포트 메타 `params` 정의로 옮기고, iframe/팝업/레이어 구분은 hmp-core 뷰어 기본 동작에 맡긴다(차이가 업무에 중요한 화면만 개별 검토).
- **처리 시점**: 호출부는 JSP 안에 있으므로 **별도 작업이 아니라 화면 재작성(재작성 섹션)의 일부로 함께 처리**한다. 리포트 섹션은 「화면별 호출 ozr → reportId 매핑표」(P1 산출물에서 파생)를 재작성 작업에 공급하는 책임만 진다.
- 경로 표기 편차(접두어 `/serp`·`serp` 혼용, `prjd190`→`PRJD190` 대소문자 불일치)는 매핑표에서 정규화해 흡수한다. `prjf735Dtl.jsp` 의 호출처 없는 `setPrint()` 는 전환하지 않는다(잘못된 코드로 확인됨).

### 5. 판독·검증

- **판독(R-07)**: ozr·odi 는 포맷 문서가 없는 상용 바이너리/XML 혼합 형식일 수 있어, 샘플 수 건으로 텍스트 추출 가능성(쿼리·라벨·밴드 구조)을 먼저 판정한다. 판독 가능 → P3 주경로, 부분 판독 → P3+P4 병용, 판독 불가 → P4(Aside 화면 확인) 주경로로 파이프라인을 조정한다.
- **검증**: 전환 단위마다 동일 데이터 조건으로 AS-IS 출력(Aside 캡처 또는 고객 제공 출력물)과 TO-BE PDF 를 대조한다. 대조 항목: 데이터 값·집계치·정렬·쪽나눔·필수 표기(직인·서명란 등). 숫자 집계가 있는 리포트는 쿼리 결과(행수·합계)를 DB 수준에서 먼저 대조해 방언 재작성 오류를 분리 검출한다.
- 검증 통과 전에는 해당 단위를 완료로 처리하지 않는다(미대조 단위는 미완으로 센다).

### 6. 별도 리포트 대상 목록(R-09) 운영

- 등재 경로 3개: ① P3·P4 모두 불가(표시 구성 확보 실패) ② R-01 확인 결과 hmp-core 미지원 기능 필수(예: 특수 서브리포트·전자서명란 등) ③ R-04 끝에 원본 없음(오류 3건). 
- 목록은 「reportId(예정)·원천 ozr·호출 화면·사유·대체안(새 레이아웃 설계 / 기능 향후 개발 / 폐기 후보)」 칼럼으로 유지하고, **재작성 곤란 프로그램 보고서(U4 별도 보고서)와 같은 문서 체계로 묶어** 사용자 판정을 받는 관문으로 쓴다. 판정 전에는 전환 완료 수에 포함하지 않는다.

### 7. 작업 목록·병렬 구성

초기 조사(RP-01·02·03·04·06)는 상호 독립이라 전부 병렬 가능하다. 본전환(RP-08~11)은 모듈별 4개 스트림으로 병렬 진행하며, 호출부는 화면 재작성 스트림이 소화한다. 예상 요소시간은 개발자 1인+AI 지원 기준이며, 전환 단위 수 추정(약 150)에 따른 값이므로 RP-05 확정 시 재산정한다.

| ID | 작업 | 선행 | 예상(h) | 병렬 |
|---|---|---|---:|---|
| RP-01 | ozr↔odi↔쿼리 대응표 전수 추출(318) | - | 8 | 병렬 A |
| RP-02 | ozr 판독 도구·형식 판정(R-07) | - | 6 | 병렬 A |
| RP-03 | SYSCOD2T 0038 코드 조회 → pinb5xx 108 실사용 확정(R-03) | C-01 | 2 | 병렬 A |
| RP-04 | 오류 3건 운영 서버 확인·처리 결정(R-04) | 고객 확인 | 2 | 병렬 A |
| RP-05 | 패밀리 그룹핑·전환 단위 확정(공유·변형 통합 설계) | RP-01·02·03 | 8 | - |
| RP-06 | R-01 지원 범위 확인 + 작성 표준·파일럿 2건(erp-h 표준 준용) | - | 16 | 병렬 A |
| RP-07 | MSSQL 방언 재작성 규칙·Oracle 함수 대응표 | RP-01, DB 이관 섹션(ERPS202612 표 구조) | 12 | - |
| RP-08 | per 모듈 전환(급여·상여·증명서 계열, 약 55단위) | RP-05·06·07 | 140 | 스트림 1 |
| RP-09 | exp 모듈 전환(약 24단위) | RP-05·06·07 | 60 | 스트림 2 |
| RP-10 | prj·qse·cms 전환(약 44단위) | RP-05·06·07 | 110 | 스트림 3 |
| RP-11 | pay·gam·eis·per.lib.js 전환(약 27단위) | RP-05·06·07 | 65 | 스트림 4 |
| RP-12 | Aside serp 화면 실행 확인(R-02·R-08, 판독 부족분) | RP-02, R-08 | 24 | 스트림과 병행 |
| RP-13 | 별도 리포트 대상 목록(R-09) 작성·곤란 보고서 연계 | RP-12 | 8 | - |
| RP-14 | 호출부 전환 매핑표(ozr→reportId) 작성·재작성 섹션 인계 | RP-05 | 6 | 병렬 |
| RP-15 | 전수 대조 검증 종합(AS-IS 출력물 대조 잔여분·집계) | RP-08~11 | 24 | - |
| RP-16 | 고아 43·제외 5 제외 목록 고정 문서화 | - | 1 | 병렬 A |
| | **소계** | | **492** | |

## 8. 메뉴 등록·권한 설정과 erp-h/serp 메뉴 명칭 충돌 대처

### 1. 근거 — HMP 메뉴·권한 구조

erp-h 저장소 `docs/work/common-admin/dev-guide/PLATFORM.md`(실측 기준 sql-h 2026-11-09) 기준.

| 표 | 뜻 | PK(격리 축) |
|---|---|---|
| `service` | 메뉴 트리 노드(FOLDER·SCREEN·SERVER 앵커) | `(system_id, tenant_id, service_id)` |
| `program` | 화면 파일(`program_path`)·서버 프로그램 | system_id 축 |
| `role` / `role_service` / `user_role` | 역할 · 역할×서비스(auth_level·data_scope) · 부여 | role PK `(system_id, tenant_id, role_id)` |
| `hmp_user` / `user_system` | 계정(시스템 무관 · 유일키 `(tenant_id, login_id)`) · 「이 계정이 이 시스템을 쓰는가」 | 계정은 tenant 축만 |
| `config` | 설정 | `(system_id, profile, category, config_key)` |

- `system_id` 는 실행 앱 설정 `framework.system-id` 에서 온다(erp-h 는 `app/src/main/resources/application.yml` 의 `ERP`). `tenant_id` 기본값은 `DEFAULT`.
- SCREEN 메뉴는 **사용자 활성 역할에 그 화면의 `role_service` 행이 있을 때만** 보이고, 폴더는 보이는 자식이 있으면 보인다. **시스템 관리자도 `role_service` 행으로 판정한다**(건너뛰지 않음).
- API 는 URL 첫 마디의 service 행 + `role_service` 부여가 없으면 403(TB-J21 · hmp `ai-context/rules/java.md`).
- 등록 수단: 팀 MCP `menu_register`(register = PROGRAM+SERVICE+i18n+role grant, inspect/grant/unregister) 또는 install/upgrade 시드 SQL. erp-h 실측 규모: service(ERP) 756행 · is_menu=Y 477(SCREEN 366) — `docs/work/common-admin/dev-guide/brief/NEW-role-service-user-links.md`.

### 2. system_id·tenant 분리 설계 (H-01·H-02)

**권장안: `system_id` 는 별도 값(가칭 `ERPS`) · `tenant_id` 는 `DEFAULT` 유지.**

| 비교 | 같은 값(ERP·DEFAULT) | 별도 값(ERPS·DEFAULT) — 권장 |
|---|---|---|
| 메뉴 혼재 | erp-h 트리 최상위에 serp 7탭이 끼어듦. 비노출이 「role 부여 누락」에만 의존(폴더는 자식이 보이면 보임) → 사고 여지 | `MenuController` 가 실행 앱 `system-id` 로만 조회 → **erp-h 사용자 비노출(H-02)이 구조로 해결** |
| ID 충돌 | service_id·role_id·config 키가 erp-h 와 한 이름공간 → 전 건 수동 회피 | PK 에 system_id 포함 → **충돌 원천 차단** |
| 설정(H-04) | config 행 공유 → 도메인·URL 값 충돌 | ERPS 행 신규(필요한 것만 복제) |
| erp-h 영향(H-06) | HMP 변경마다 erp-h 메뉴 검증기(`menu_env_check` TOP_ORDER 등 CA-32 · `docs/work/common-asis/brief/MENU.md`)와 충돌 위험 상시 | erp-h 쪽 service·role 행 무변경 → 승인 부담 최소 |
| 비용 | 없음 | hmp 플랫폼 시드(`${SYSTEM_ID}`)로 ERPS 시스템 기초(플랫폼 공통 메뉴·COMMON 역할·CONFIG) 신설 + 계정마다 `user_system(ERPS)` 행 필요 |

- tenant 를 `DEFAULT` 로 두는 이유: 계정 유일키가 `(tenant_id, login_id)` 라서 erpadmin 등 기존 계정을 그대로 쓰려면(D-05) 같은 tenant 여야 한다. 고객사 축 분리는 D-01(단일 고객사) 전제에서 불필요.
- erps26 의 `system-id` 지정은 클론된 erps26 저장소 자체의 `application.yml`(또는 환경변수)로 한다 — datasource.yml 과 무관.
- H-03(`HMP.datasource` 에 `ERPS202612` 등록 방식)·H-04(CONFIG 복제 범위)는 이 권장안 전제로 리드와 확정한다.

### 3. 메뉴 등록 계획

1. **트리 형태 — 그대로 이식**: `serp메뉴트리.md` 의 폴더 83·프로그램 315 를 계층·이름·형제 순서 AS-IS 유지로 등록한다(erp-h 공통 컨버전 원칙 CA-08 과 같은 사상 · 재구성은 현업 혼란 비용이 큼). 상단 7탭(공통·경비·인사·인력/영업·프로젝트·안전보건·시스템)은 최상위 FOLDER + `biz_group` 으로. 「귀향여비」(화면 주소 없는 빈 항목 1)는 등록 보류 목록에 둔다.
2. **일괄 시드 + 묶음별 활성화**: `serp메뉴트리.md` 에서 `service`/`program`/`service_i18n`/`biz_group` 시드 SQL 을 생성기로 일괄 생성하되 **권한 미부여 상태**로 넣는다 — SCREEN 은 `role_service` 행이 없으면 메뉴에 안 보이므로 미완성 화면이 노출되지 않는다. 묶음(업무그룹)별 재작성 완료 시 `menu_register`(program_path 연결·grant) 또는 업그레이드 SQL 로 활성화한다. service_id 는 serp AS-IS 프로그램 ID(`cma100` 등 URL 마지막 마디) 기반으로 한다.
3. **erpadmin owner 절차(D-05·M-01·M-02)**: 활성화 → erpadmin 역할에 grant → erpadmin 로그인 시험 → 통과 후 사용자(현업) 역할 지정. menuHConf(메뉴설정 화면) 재개 여부는 리드 결정 사항으로 두고(2026-11-20 한시 중단 이력), 그 전까지는 시드 SQL·`menu_register` 로만 등록한다.
4. **API 앵커 동시 등록**: 재작성 프로그램의 URL 첫 마디마다 `service_type=SERVER` 앵커 행과 `role_service` 부여를 시드에 함께 넣는다(누락 시 403 — TB-J21).

### 4. 권한 설정 계획

- **erpadmin 실측(M-01)**: erp-h 에서 erpadmin = 시스템관리자 · 역할 `SYS_ADMIN` · 「시스템」 메뉴만, 업무 화면 권한 없음(`docs/work/common-admin/S6-users.md`). HMP 는 관리자도 `role_service` 로 판정하므로 **ERPS 에 개발용 업무 역할(가칭 `ERPS_DEV_ALL`)을 만들어 serp 전 화면을 부여하고 erpadmin 에 매핑**해야 시험이 가능하다. SYS_ADMIN(ERPS)도 별도 시드.
- **role 초기 설계**: serp 권한그룹·역할그룹·메뉴권한·사용자권한 데이터(M-04 · serp DB 읽기 접근 C-01 선행)를 추출해 HMP `role(ASSIGN)`·`role_service(auth_level·data_scope)`·`user_role` 매핑 초안을 만든다. serp 의 권한그룹/역할그룹 2축은 HMP role 1축 + RULE(자동 부여)·COMMON(전원) 유형으로 대응한다. 레벨 뜻은 화면마다 권한 정의표로 정한다(TB-J05).
- **운영**: 당분간 sysadmin=erpadmin(D-05). 데이터 범위는 `role_service.data_scope` + RowScope 선언(`DATA_SCOPE` 설정에 `ERPS202612` 표 선언 — PLATFORM.md 6-5)을 재작성 작업과 함께 진행한다.

### 5. 명칭 충돌 대처 방안 (사용자 지시 핵심)

**실측 대조 표본** (2026-12-08 `menu_search` · serp 시스템 탭 vs erp-h 현행 메뉴):

| serp 메뉴 (URL) | erp-h 실측 | 관계 |
|---|---|---|
| 권한그룹 `/auth/authGrp` | COB01 「권한그룹」 · MENU_SC_ROLE 폴더 | 동명 |
| (권한현황) 권한그룹-메뉴/-사용자, 사용자-권한그룹 `/auth/*Info` 3건 | COD30·COD10·COD20 동명 3건 | 동명 |
| (변경이력) 사용자·권한그룹 2건 | COD40·COD50 | 동명 |
| 사용자정보 `/usr/usrMng` | COA02 「사용자정보」 · ca-employee | 동명 |
| 메뉴정보 `/mnu/mnuMng` | COZ04 · ca-service 「메뉴정보」 | 동명 |
| 겸직정보 `/usr/deptCrent` | COA04·ca-org-assignment 「사용자겸직정보」 | 유사 |
| 시스템공통코드 `/ccd/comCodeMng` | COA01 「공통코드」 · ca-code | 유사 |
| 거래처코드 `/ccd/tradeCode` | COA05·ca-partner 「거래처관리」 | 유사 |
| (반례) 휴가원작성 `/coma/cma100` | erp-h 메뉴 검색 0건 | 충돌 없음(serp 고유) |

같은 vPlus 계열이라 이름이 겹쳐도, 사용자 지시대로 **내용은 전혀 다를 수 있다**는 전제로 건별 판정한다. serp 내부 동명(공통 탭 개인용 ↔ 업무 탭 관리자용 쌍: 휴가원작성·잔업신청 입력·개인별 인사정보·프로젝트 현황 등 10여 건)도 URL 이 달라 별개 프로그램이며 대조표에 포함한다.

**대처 4원칙**:
1. **ID/URL 원천 분리** — system_id 분리로 service·program·role PK 충돌이 구조적으로 없음. 화면 파일(program_path)은 erps26 앱 안에만 있어 erp-h 와 물리 분리.
2. **노출 분리** — system_id 분리로 erp-h 사용자에게 serp 메뉴 비노출(2절). 역부여(erps26 사용자에게 erp-h 메뉴) 역시 불가.
3. **전수 대조표(M-03) → 건별 판정** — erp-h 메뉴·프로그램 추출본(이름·ID·URL · is_menu=Y 477 규모) × serp 315 전수 대조 후 건별로: **별개 유지**(기본값 — 이름만으로 통합하지 않음) / **통합 검토**(serp 시스템 탭의 플랫폼성 화면 — 권한관리 6·권한이력 6·기초정보 중 사용자·코드 계열·메뉴정보 등 약 19개는 hmp-core/CO 기존 화면 대체 후보 → 재작성 제외 가능, 공수 절감) / **개명**(erps26 안에서 혼동을 일으킬 때만 — AS-IS 이름 유지가 기본).
4. **현업 확인 관문(M-06)** — 「통합」·「개명」 판정 건은 현업 설명을 듣고 확정. M-05 사용 빈도는 폐기 후보 판단 보조.

### 6. 실행 작업 (MN-*)


| ID | 작업 | 예상(h) | 선행 | 병렬 메모 |
|---|---|---:|---|---|
| MN-01 | system_id·tenant 결정 확정(H-01·H-02) — 권장안 ERPS·DEFAULT 를 리드·사용자와 확정, H-03·H-04 적용 방식 합의 | 2 | H-01 · H-02 | 최선행. 스트림 ① |
| MN-02 | ERPS 시스템 기초 시드 — hmp 플랫폼 시드(${SYSTEM_ID})로 시스템 등록·플랫폼 공통 메뉴·SYS_ADMIN/COMMON 역할·CONFIG 생성, erpadmin user_system(ERPS) 행·SYS_ADMIN 부여 | 6 | MN-01 · A-06 | 스트림 ① · MN-03~05 와 병렬 |
| MN-03 | erp-h 메뉴·프로그램 목록 추출(M-03 — 이름·service_id·URL·program_path, is_menu=Y 477 전수) | 2 | M-03 | 스트림 ② · 즉시 착수 가능(menu_search/리드 HMP 조회) |
| MN-04 | serp(315) × erp-h 전수 대조표 작성 — 동명·유사 자동 대조 + serp 내부 동명 쌍 표시, 건별 판정 초안(별개/통합/개명) | 6 | MN-03 | 스트림 ② |
| MN-05 | 동명·유사 건별 판정 확정 — 현업 확인 관문(M-06) 운영, 판정 결과를 메뉴 시드·재작성 목록에 반영 | 6 | MN-04 · M-06 · G-01 | 현업 일정 의존 · 다른 스트림과 병렬 |
| MN-06 | serp 시스템 탭 플랫폼성 화면(권한관리 6·권한이력 6·사용자·코드·메뉴정보 등 약 19개)의 hmp-core/CO 기존 화면 대체 판정 — 재작성 제외 후보 확정 | 4 | MN-04 | MN-05 와 병렬 가능 · 결과는 재작성 범위 섹션에 전달 |
| MN-07 | 메뉴 시드 생성기 — serp메뉴트리.md → service/program/service_i18n/biz_group 일괄 SQL(폴더 83·프로그램 315 자리, 권한 미부여 비노출 상태, SERVER 앵커 포함) 생성·적용 | 8 | MN-01 · MN-02 | 스트림 ① · MN-04·09 와 병렬 |
| MN-08 | 묶음별 활성화·권한 부여 절차서 — menu_register/grant 운용 단계(M-01·M-02: 활성화→erpadmin grant→시험→사용자 지정), menuHConf 재개 여부 리드 확인 | 3 | MN-02 | 문서 작업 · 병렬 가능 |
| MN-09 | serp 권한 데이터 추출(M-04 — 권한그룹·역할그룹·메뉴권한·사용자권한) + 메뉴별 사용 빈도(M-05) | 4 | C-01 | 스트림 ③ · serp DB 접근 확보 즉시 |
| MN-10 | erps26 role 초기 설계 — serp 권한그룹→HMP role/role_service(auth_level·data_scope) 매핑 초안, 개발용 ERPS_DEV_ALL 역할·erpadmin 매핑 시드 | 8 | MN-09 · MN-02 | 스트림 ③ |
| MN-11 | 사용 빈도 기반 폐기 후보 표시 — M-05 결과를 대조표·재작성 우선순위에 반영 | 2 | MN-09 · MN-04 | 소작업 · 병렬 |
| MN-12 | 검증 — 등록 결과 ↔ serp메뉴트리 전수 대조(폴더 83·프로그램 315 셈), erp-h 계정 로그인으로 비노출 확인, erpadmin 전 메뉴 접근·403 시험 | 6 | MN-07 · MN-10 | 합류점 · 묶음 활성화마다 반복 수행 |

소계 **57h**.

병렬 스트림: ① 결정·시드(MN-01→02→07) ② 대조(MN-03→04→05·06) ③ serp 권한 추출(C-01→MN-09→10) 세 갈래가 동시 진행 가능하고, MN-12 검증이 합류점이다. 합계 약 55h(개발자 1인+AI 기준).

## 9. 리스크·미결 사항과 별도 보고서 운영

### 9-1. 미결(결정·수집 대기) — 계획서 반영 방침

| 항목 | 내용 | 방침 |
|---|---|---|
| A-08 | 공사·하자 외에 erp-h 에서 더 뺄 기능(H사 전용 기능·설정) 여부 — 미정 | 클론 직후 「H사 전용 기능 식별」 점검 1건(약 4h)을 B-02 위생 점검에 붙여 수행하고, 발견분은 사용자 결정 후 배제 목록에 추가 |
| A-01·A-03 | 명칭 체계 · erp-h 이후 변경 반영 방식 | 가칭(erps26)으로 진행. 클론 권장안 (a)가 두 결정을 모두 수용(3장 §2) |
| W-08 | 2026-04 SERP 작업 원본 문서(phase0-report.md·mapping-rules.md) | 확보되면 RW-01 파일럿 전에 매핑 규칙을 선반영해 단가·규칙 중복 수립을 방지 |
| G-03 | 다국어 필요 여부 | 기본값 「한국어만」으로 산정했다. 재작성 사이클이 i18n 라벨을 함께 생성하므로 G-03 이 「필요」로 확정되면 번역 작업만 추가 산정 |
| G-02 | 세션·인증·개인정보 정책 요구 | 개발 단계(D-04)는 erp-h 설정 승계, 고객 요구 수집 후 반영 |

### 9-2. 주요 리스크

| 리스크 | 완화 |
|---|---|
| 같은 HMP 스키마 공유로 erps26 작업이 erp-h 에 영향 | 4장 §4 통제(ERP 행 변경 0 가드 · up/down 의무 · 리드 승인). erp-h 쪽 변경이 필요해지면 중단 후 사용자 승인(D4 예외) |
| serp DB 접근(C-01) 지연 | 각 트랙의 선행 가능 작업을 먼저 소진(2-2 원칙). 스키마 초안은 소스 추정(MG-04)으로 선진행하되 추정 표식 의무 |
| 동명 메뉴를 내용 확인 없이 통합/재사용 | 8장 §5 대처 4원칙 — 기본값은 「별개 유지」, 통합·개명은 현업 확인(M-06) 후에만 |
| 재작성 공수 추정 오차(단가 3/5/7~8h) | 파일럿 2건(RW-01)으로 단가 보정 후 묶음 전개. 진행 대장(315행)으로 분모 고정 |
| pinb5xx 조합 리포트 108건의 실사용 범위 불명 | RP-03(SYSCOD2T 0038 코드 조회)으로 확정 — 실사용 코드만 전환해 과잉 작업 방지 |
| 더존 전표 연계 대응 기능 부재 가능성(W-02) | 전표 연계부 분리 재작성 + W-09 향후 개발 목록 등록(6장 §3) |

### 9-3. 별도 보고서 2종 (사용자 지시)

| 보고서 | 내용 | 산출 작업 |
|---|---|---|
| 재작성 곤란·검토 필요 프로그램 보고서 | 양식·선정 기준·현 시점 후보 12건은 6장 §4 | RW-07(1차는 RW-02 직후 · 묶음 진행 중 수시 갱신) |
| 별도 리포트 작성 대상 목록(R-09) | hmp-core 리포트로 전환 불가 판정분 | RP-13(재작성 곤란 보고서와 같은 문서 체계로 연계) |

### 9-4. 완료 판정

- 프로그램 재작성: 진행 대장 315행 기준 잔여 0 + 전건 검증(설계서 대조 차이 0 · 브라우저 walk 통과 · erpadmin 메뉴·권한 등록 확인).
- 리포트: 전환 단위 전수 집계(RP-15)에서 미완 수 0 또는 별도 리포트 목록 등재.
- 메뉴: 등록 결과 ↔ serp메뉴트리 전수 대조(폴더 83·프로그램 315 셈 · MN-12) + erp-h 계정 비노출 확인.
