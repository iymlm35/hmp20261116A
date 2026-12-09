# MSSQL 스키마 스크립트 백업·복구 도구 — 계획서 (판 6)

- 작성일: 2026-12-09
- 판 이력
  - 판 1: 스키마 export/import 도구.
  - 판 2·3: 개발자 서버 동기화 중심. 앱 동작(메뉴·설정 보존, feature-db-sync)과 엮어 설계.
  - 판 4: 사용자 정정 — 「이 도구는 erp·erp-h 와 직접 관계없는 **DB 백업·복구 관리 도구**다. 지정 스키마의 객체와 데이터를 스크립트로 export 해 git 저장소에 push 해서 백업과 형상관리를 한다.」 앱 관련 내용을 빼고 다시 씀. 같은 날 보완: 행 수 재측정 · 테이블 데이터 유형 분류 연결 · 검증(V1·V2) · 표 처리 판정 순서(결정 9) · 소스 위치(결정 8) · 실행 경로·주기 고정 안 함(결정 4·6) · 1434·23302 밖의 DB 지원. 흐름도를 그리며 도구 안의 git 연동·증분 동기화(`plan`·`apply`)·승인 파일을 자세히 설계함.
  - 판 5: 사용자 정정 — 「export 는 항상 전체 스키마와 객체다. export 는 DBMS 접속 정보 확인 · export 경로 확인 · export 결과 확인. export 결과 push 는 git-scm 등에서 진행. import 일부 또는 전체의 선택은 사용자가 git diff 등으로 판단한다. 일부는 DB 도구로 진행한다. 그러므로 import 대상은 전체이다. import 는 DBMS 접속 정보 확인 · import 경로 확인 · import 결과 확인. hmp 는 hmp20, hmp55, hmpty 등이 될 수 있다.」 → 도구 안의 git 연동과 증분 동기화를 뺌.
  - **판 6**: 사용자 지시 — 「export 와 import 프로세스는 독립적이다」 · 「import 실패의 경우 rollback 되어야 한다」 · 「json 파일은 임시 구성이며 이후 1Password, Proton Pass, Vaultwarden 등이 선정되면 대치할 것이다」 · 「계획서 전체 내용을 문맥 흐름에 맞게 업데이트」 → 접속 정보·작업 경로를 작업마다 JSON 설정 파일과 파라미터로 받음(DB 등록·PC 설정 파일 폐지) · import 를 트랜잭션 하나로 묶어 실패하면 ROLLBACK · 계획서 전체를 판 5·6 범위로 다시 씀.
    - 같은 날 보완:
      - 「hmp 스키마 동기화를 실행하는 담당자는 민감 데이터도 담당한다」 → 민감 데이터 처리의 책임자를 실행 담당자로 정함(§0 · §3-3 · 결정 1).
      - 「로그 데이터가 필요하면 DB 도구로 진행한다」 → 로그성 표는 늘 구조만 export 하고, 데이터가 필요하면 DB 도구로 옮김(§1-2 · 결정 2).
      - 「import, export 시점은 담당자가 판단한다. import 대상도 담당자가 판단한다」 → 시점·대상은 실행 담당자의 판단, 도구의 확인 장치는 그 판단을 돕는 것으로 정리(§1-3 · §6-2 · 결정 3·5·6).
      - 「개발에 192.168.1.21:23302 / ERPH202611A 를 사용하며 오류나 예외가 나면 rollback 되어야 한다. 192.168.1.170:1434 / ERP 는 readonly 다. import 직전 export 폴더는 담당자가 판단한다」 → §8-2 개발에 쓰는 DB 신설 · 프로그램 예외도 rollback(§6-2) · 결정 5·7·11.
      - 「민감 데이터가 git 이력에 남음은 프로그램이 판단할 것이 아니므로 삭제」 → §11 에서 그 위험 줄 삭제.
      - 「민감 데이터를 실행 담당자 한 사람이 맡음도 뺀다」 → §11 에서 삭제.
      - 「저장소 비대는 이 프로그램 영역이 아니다」 → §11 에서 삭제.
      - 「export, import 는 git 과 무관하므로 관련 내용은 제거하거나 업데이트한다」 → 도구 안의 git 검사, git 저장소 운영(원격·비공개·결정 4), git diff 로 비교한다는 설명을 지우거나 「이전 export 폴더와 비교」로 바꿈 · 제목의 「형상관리」를 「복구」로.
      - 「반쯤 바뀐 채 남음」 두 줄은 트랜잭션·rollback 으로 이미 막히는 위험이라 §11 에서 뺌(rollback 은 §6-2 · §8-2).
      - 「문서 전체 문맥에 맞추어 업데이트」 → rollback 사유(SQL 오류·프로그램 예외·연결 끊김·중단·V2 불일치)와 트랜잭션 범위(BEGIN 부터 ④ 까지)를 §4-2·§6-2·§6-3·§7·흐름도에서 같게 맞춤 · `--force` 를 명령 표와 흐름도에 넣음 · §0 실행 담당자 판단에 `preExport` 추가 · `allowWrite`·`keepRows` 설명을 1434 읽기 전용에 맞춤 · 판 6 이력을 항목별로 나눔.
      - 「잘못 고른 export 를 import, 다른 DB 를 대상으로 착각, 그 DB 를 쓰는 앱이 잘못 연결됨은 실행하는 담당자 책임이다」 → §11 에서 세 줄 삭제 · §0 실행 담당자 줄에 책임으로 적음.
      - 「테이블 사이 시점 어긋남은 이 프로그램이 관여할 내용이 아니다」 → §1-3 시점 일관성 절 · §1 비교 표의 시점 일관성 줄 · §11 「export 중 쓰기」 줄 삭제 · 결정 3 을 「실행 시점」으로 바꿈(스냅샷 격리 요청 내용 삭제).
      - 「export 와 import 시점은 담당자 판단이므로 삭제한다」 → §11 의 「DDL 생성 누락 · 데이터 빠짐(export 직후 V1 · import 의 COMMIT 직전 V2)」 줄 삭제. V1·V2 검사는 §6-3 에 그대로. 이어서 실행 시점을 다루는 문장도 삭제: §0 실행 담당자 줄의 「export·import 시점」 · §6-2 「import 시점은 실행 담당자가 판단」 · §8 「실행 주기·시각은 고정하지 않는다 · 시점을 판단해」 · 결정 3·6(번호만 남김) · §11 스키마 잠금 대응의 「앱을 쓰지 않는 시점을 판단」.
      - 「스케줄러는 이 프로그램과 무관하다」 → §5-1 `prompt` 비고 · §6-3 종료 코드 · §8 실행 · §8-1 README · §9 단계 8 에서 스케줄러 내용 삭제.
      - 「그 DB 를 쓰는 앱이 멈춤 · ROLLBACK 도 시간이 걸림은 담당자 영역으로 이 프로그램이 관여할 내용이 아니다」 → §11 「import 동안 스키마 잠금」 줄 삭제 · §6-2 의 「앱이 막힌다」 설명 삭제. 이어서 그 때문에 두었던 「다른 연결이 있으면 멈춤 · `--force`」 확인도 삭제(§4 명령 표 · import 흐름도 · §6-2).
      - 「판·정렬·권한이 다른 대상은 담당자 책임이지만, 전체 import 이므로 생길 수 있는지 확인」 → 두 DB 실측(§5-3)과 검증 결과를 「반영하기」 → 프로그램이 만드는 방식으로 막을 것을 반영. 내용은 다음과 같다.
        - varchar 리터럴도 `N'…'` 로 씀(§3-2).
        - 이름순은 Python 서수 정렬로 함 · 기본값 옵션은 적지 않음 · 모듈 SET 옵션 보존(§3-1).
        - 객체 권한 파일 추가 · manifest 에 서버 정렬·의존 순서·기능별 최소 판·대소문자 불일치 참조(§2).
        - 호환성 검사에 서버 정렬·대소문자 구분·기능별 최소 판 추가 · 권한 검사를 스키마 있음/없음으로 나눔 · 도구가 읽는 카탈로그(§5-3).
        - 보관은 `SELECT INTO` 로 함 · 모듈은 DROP 하지 않고 `CREATE OR ALTER` · 권한 다시 부여 · 의존 순서는 `sys.dm_sql_referenced_entities` 로 구함(§6-1).
        - 로그·데이터 파일 여유 어림 기준 · 디스크 여유를 볼 수 없으면 경고(§6-2).
        - V2 에 권한·모듈 SET 옵션 비교(§6-3).
        - 그 밖에 §4-2 흐름도 · §7 · §9 · §9-1 · 결정 7 · §11 을 같이 맞춤.
      - 「DB 가 바뀌지 않았는데 export 하는 것은 담당자 책임이다」 → §11 「출력이 결정적이지 않음」 줄과 §9-1 T1(같은 DB 두 번 export) 삭제 · T2 통과 기준을 「처음 export 와 바이트 단위로 같음」으로. §3-1 결정적 출력 원칙과 T2·T3 은 그대로.
      - 「판·정렬이 다른 대상은 현재는 고려하지 않는다. 버전 16 인 SQL Server 2022 를 대상으로만 한다」 → 결정 12 신설 · 판(16)이나 정렬이 다르면 export·import ① 에서 멈춤(지원하지 않음)으로 바꿈(§4 흐름도 · §5-3 · §7 · §11). 그런 대상을 위해 넣었던 것은 뺌 — varchar `N'…'`(§3-2 는 `'…'` 로 되돌림) · 이름 서수 정렬 · 기본값 옵션 생략(§3-1) · 기능별 최소 판 · 대소문자 불일치 참조 · 판에 따른 조회(§2 · §5-3 · §8) · 보관 `SELECT INTO`·`COLLATE`(§6-1) · T8 의 é·€ · T12 ①③ 의 다른 판·정렬 시험. 일정 약 13.5일.
      - 「import 대상 DB 의 사용 가능한 용량을 확인할 수 있는가」 → hmp 계정으로 다시 실측해 §6-2 를 고침. 파일 안 빈 공간과 최대 크기는 볼 수 있다. 디스크 빈 공간과 tempdb 사용량은 볼 수 없다. 데이터 파일 증가 단위는 64MB 다(앞에 적은 「8GB」는 페이지 수 8192 를 잘못 읽은 것).
      - 「import 실행 전 import 파일 크기와 대상 DB 용량을 확인해 경고한다. 확인하지 않고 실패한 것은 담당자 책임이지만 실패하면 rollback 되어야 한다」 → 용량 확인을 멈춤에서 **경고만**으로 바꿈. import 파일 크기는 같은 PC 의 export 폴더에서 잰다. 공간 부족(오류 9002·1105)도 실행 중 오류로 ROLLBACK·종료 코드 2(§6-2 · import 흐름도 F2·W2 · X8 삭제). §0 실행 담당자 줄 · §6-3 종료 코드 · §7 · §9 단계 5 · T9 · §11 을 맞춤 · T16 추가.
      - 「도구 계정의 권한이 모자람에 대해서는 권한 부족으로 발생되는 오류내용을 표시하고 종료한다」 → 실행 전 권한 검사는 그대로 둠(사용자 선택 「사전검사 유지」). 검사를 지나 실행 중에 권한 부족 오류가 나면 오류 번호·메시지·실패한 파일·문장·객체를 표시하고 종료한다(import 는 ROLLBACK, export 는 manifest 에 실패 기록 · 종료 코드 2). 디스크 빈 공간 조회의 오류 300·297 만 예외로 경고(§5-3 · §6-2). export 흐름도에 실행 중 오류 칸(X9) 추가 · import 흐름도 · §6-3 · §7 · §9 · §11 을 맞춤 · T17 과 dbo 소유 시험 스키마 `HMP_D` 추가. 교차 검토로 함께 고친 것: 사전검사 표에 export 원본 권한 줄 추가 · 스키마 있음/없음 줄에 DB 의 CREATE TABLE/VIEW/FUNCTION/PROCEDURE/TYPE 보충 · 권한 부족 번호에 1088·4902 추가 · 흐름도의 V1·R1·V2·용량 확인 단계에 오류 화살표 · 「실패」 export 에 실행 중 오류로 멈춘 것 포함(§6-3 · §7) · §11 의 tempdb 비교·시험 스키마 소유 표현.
      - 「import 는 성공하는데 다른 사용자가 사용할 수 없는 경우는 이 프로그램 문제가 아니라 DBA 와 담당자 책임이다」 → §0 실행 담당자 줄에 책임으로 적음. 사용자 선택 「권한 기능도 삭제」에 따라 객체 권한 기능을 뺌: `permissions.sql`(§2) · import 의 권한 다시 부여(§4-2 · §6-1 순서 ⑧ 삭제, ⑨·⑩ → ⑧·⑨) · V1·V2·manifest 의 객체 권한(§4 흐름도 · §6-3) · 「대상에만 있는 권한」 등 규칙상 차이 사유 · 대상 권한 검사의 스키마 CONTROL(§5-3 · 흐름도 C2 · §9-1 — 대신 도구가 쓰는 스키마의 SELECT·INSERT·UPDATE·DELETE 를 검사) · §7 · §9 단계 2·5·6 · T14 의 권한 부분 · §11 줄은 「모듈 SET 옵션이 바뀜」만 남김. 모듈 SET 옵션 보존과 `CREATE OR ALTER` 는 그대로. 일정 약 13일.

## 0. 한 줄 요약

지정한 DB·스키마의 **객체 DDL 과 데이터를, 항상 스키마 전체를, 결정적(항상 같은 입력 → 같은 출력) SQL 스크립트로 export** 한다. **import 는 export 결과로 대상 스키마를 통째로 다시 만든다.** 실패하면 import 전 상태로 되돌린다(rollback). export 결과를 어떻게 보관·비교할지는 도구 밖의 일이다. 일부만 반영할지는 사용자가 판단하고, 일부 반영은 DB 도구로 한다.

| 구분 | 내용 |
|---|---|
| 프로그램 | Python 명령 `hmpdb` 하나. `export` 와 `import` 는 서로 독립이다. 다른 PC·다른 때에 따로 실행한다 |
| 대상 DB | 접속할 수 있는 **SQL Server 2022(버전 16)** DB 는 무엇이든. 판·정렬이 다른 대상은 지금은 고려하지 않는다(§5-3 · 결정 12). 처음 쓸 것: `192.168.1.170:1434` / `ERP` (서버 이름 `sql-h`, **읽기 전용** — export 만) · `192.168.1.21:23302` / `ERPH202611A` (서버 이름 `VPC033\MSSQL2022DEV`, 개발·시험 대상 — 오류·예외면 rollback) (§8-2) |
| 대상 스키마 | 고정하지 않음 — `HMP`·`hmp20`·`hmp55`·`hmpty` 등. 다른 이름의 스키마로 import 할 수 있음 |
| 접속 정보·작업 경로 | 작업마다 JSON 설정 파일로 주고, 파라미터로 덮어쓸 수 있음. JSON 은 **임시 구성**이며, 비밀 저장소(1Password·Proton Pass·Vaultwarden 등)가 정해지면 바꾼다(§5-1) |
| 실행 담당자 | export·import 를 실행하는 담당자가 판단한다 — **import 대상**(어느 DB·스키마에 쓸지, §5-1 `allowWrite`) · **민감 데이터**(민감 칸·표 처리 결정, 경고 확인, export 결과를 넘기기 전 확인, §3-3) · **import 직전 export**(`preExport` 를 둘지, §6-2) · **대상 용량**(import 전 용량 경고를 보고 대상 서버의 디스크 여유를 확인, §6-2). 도구의 확인은 그 판단을 도울 뿐이다. 잘못 고른 export 를 import 한 일, 다른 DB 를 대상으로 착각한 일, 서버마다 달라야 하는 행을 덮어 그 DB 를 쓰는 앱이 잘못 연결된 일, 용량을 확인하지 않고 진행해 실패한 일은 실행 담당자 책임이다(실패한 import 는 ROLLBACK 된다). **import 는 성공했는데 다른 사용자가 객체를 쓰지 못하는 일**(다시 만든 객체의 권한이 없어짐 — 도구는 객체 권한을 다루지 않는다, §6-1)은 DBA·실행 담당자 책임이다. 예: 두 DB 에는 `vplus40` 에게 준 GRANT 13건이 있다(§5-3 실측) |
| 도구가 하지 않는 것 | export 결과의 보관·비교(도구 밖) · 일부(증분) import(DB 도구로 함) · 로그 데이터 옮기기(필요하면 DB 도구로 함) · 앱(erp·erp-h) 설정·메뉴 같은 업무 판단 |

---

## 1. 왜 스크립트인가 — .bak 과 비교

| 항목 | .bak (DB 백업) | 스크립트 (이 도구) |
|---|---|---|
| 단위 | DB 전체 | **스키마 하나** |
| 일부만 바뀐 경우 | 무엇이 바뀌었는지 알 수 없음 | 텍스트 파일이라 이전 export 폴더와 비교해 객체·행 단위로 보고, 일부만 DB 도구로 반영하거나 전체 import |
| 다른 서버로 옮기기 | 같은 판 이상 SQL Server 에 DB 통째 복원 | 스키마만 다른 DB 에 만들기 · 다른 이름의 스키마로도 가능 |
| 복원 속도·정확성 | 빠르고 완전 | 느림(스크립트 실행). 도구가 정확히 만들어야 함 → 검증(§6-3) |
| 큰 로그 테이블 | 문제없음 | 구조만 export. 데이터가 필요하면 DB 도구로 (§1-2) |

**판단**: 이 도구는 「스키마 단위 백업·복원」에 맞다. **.bak 을 완전히 대체하지는 못한다**(큰 로그 데이터). 그래서 로그성 데이터는 이 도구로 옮기지 않고, 필요하면 DB 도구로 옮긴다. 재해 대비는 .bak 을 함께 두는 것을 제안한다(§10 결정 2).

### 1-1. 실측 — 두 DB 규모 (2026-12-09, hmp 계정 읽기 전용 조회)

묶음은 테이블별 데이터 유형 분류([HMP_테이블_데이터유형_분류.md](HMP_테이블_데이터유형_분류.md))의 백업 권장을 따른다. 행 수는 힙·클러스터 인덱스 기준(`COUNT_BIG(*)` 와 일치 확인), MB 는 인덱스 포함 사용량이다.

| 묶음 | 1434 / ERP | 23302 / ERPH202611A | export 기본값 |
|---|---|---|---|
| 기준·설정·정의·조직·업무·지식·개발·시험 정의 | 609개 · 94만 행 · **380MB** | 570개 · 86만 행 · 353MB | 구조 + 데이터 |
| 로그·감사·통계 · 실행 상태 · 시험 결과 | 164개 · 211만 행 · **7.3GB** | 151개 · 188만 행 · 4.3GB | **구조만** |
| 백업·레거시 사본 (`_bak_*` `bak_*` `zz_bak_*` `*_bak_*` `_legacy_*`) | 178개 · 116만 행 · 174MB | 173개 · 114만 행 · 171MB | **제외** |
| 데이터 포함 테이블 중 큰 것 | `label` 41만 행 · `partner`·`partner_ext` 각 7.9만 행 · `message` 6만 · `exchange_rate` 5.2만 | `label` 35만 행 · `message` 5만 · 나머지 같음 | 버킷 나누기 (§3-2) |
| 함수·뷰·프로시저 · 시퀀스 | 57 · 402 | 49 · 387 | 구조 |
| PK 없는 테이블 | 181 (데이터가 있는 일반 테이블 중 1개) | 177 (같음) | §3-2 |

데이터 포함 380MB 는 SQL 텍스트로 바꾸면 수백 MB 가 될 것으로 본다(추정 · export 폴더 크기는 T9 에서 실측).

### 1-2. 로그성 데이터를 export 하지 않는 이유

- 7GB 의 대부분이 계속 쌓이는 행이다. 넣으면 export·import 시간과 export 폴더 크기가 스무 배 가까이 커진다(380MB → 7.7GB).
- 복원할 때도 로그는 보통 필요 없거나, 대상 서버 고유 기록이라 덮으면 안 된다. 그래서 import 는 이런 표의 대상 데이터를 유지한다(§6-1).
- **로그 데이터가 필요하면 DB 도구로 옮긴다.** 이 도구는 로그성 표(`LOG`·`RUN`·`TEST` 유형)를 늘 구조만 export 한다. 다른 DB 로 로그 행을 옮기거나 특정 기간만 가져오는 일은 DB 도구(SSMS 등)로 한다.

---

## 2. export 폴더 구성

export 한 번의 결과는 폴더 하나다. 경로는 고정하지 않는다(§5-1). 이 폴더를 어떻게 보관·비교할지는 도구 밖의 일이다.

```text
<export 경로>/                            예: D:\backup\hmp-schema\sqlh-1434-ERP\HMP
  manifest.json                           원본 서버 이름·판·서버 정렬·DB 정렬·호환성 수준 · DB·스키마 · export 시각 · export 한 PC · 규칙 파일 해시 · 도구 판
                                          · 의존 순서 (§5-3)
                                          · V1 결과(통과·변동·실패) · 검증 기준값(§6-3: 표별 건수·체크섬·처리, 객체 유형별 개수, 객체별·파일별 해시, 모듈 정의 해시·줄 수·SET 옵션)
  schema/
    00_schema.sql                         CREATE SCHEMA
    types/  sequences/  tables/<표>.sql    (칸·DEFAULT·CHECK·PK·UK·인덱스)
    foreign_keys/<표>.sql  views/  functions/  procedures/  triggers/
    extended_properties.sql
  state/
    sequences_current.sql                 시퀀스 현재값 (자주 바뀌므로 DDL 과 분리)
  data/
    <표>.sql                              작은 표: 한 파일
    <표>/00.sql … 0f.sql                  큰 표: PK 해시 버킷 16개 (§3-2)
  report/
    export_<yyyymmdd-hhmmss>.md · .json   export 보고서 (V1 결과·경고)
```

- **항상 전체다.** export 할 때마다 스키마의 모든 객체와 규칙에 따른 데이터를 다시 쓴다. 이번에 만들지 않은 이전 파일(사라진 객체, 구조만으로 바뀐 표의 데이터 등)은 지운다. 그래서 폴더가 늘 이번 export 의 모습 그대로다.
- 같은 경로에 다른 DB·스키마의 export 가 있으면 덮지 않고 멈춘다(manifest 로 판단).
- **설정 JSON(§5-1)은 비밀번호가 들어갈 수 있으므로 export 폴더 안에 두지 않는다.**

---

## 3. export 형식 — 바뀐 곳만 다르게 나오도록

### 3-1. 원칙

| 원칙 | 방법 | 이유 |
|---|---|---|
| 결정적 출력 | 객체·칸·제약은 이름순으로, 행은 PK 순으로. 공백·대소문자·리터럴 형식 고정. 생성 시각은 manifest 에만 기록 | 바뀌지 않은 객체·행은 diff 가 0 이어야 한다 |
| 객체 하나 = 파일 하나 | `tables/label.sql` 등 | 객체 단위로 비교하고, DB 도구로 일부만 반영하기 쉽다 |
| 행 하나 = 줄 하나 | `INSERT INTO [HMP].[label] ([system_id],…) VALUES (N'ERP',…);` | 한 행이 바뀌면 diff 도 한 줄. 파일 자체가 그대로 실행 가능한 SQL 이다(SSMS·DB 도구에서도 실행) |
| 자동 생성 이름 정규화 | `DF__label__use_y__3A4B…` 같은 시스템 생성 제약 이름은 export 에서 **이름 없는 형태**로 쓴다 | 같은 정의인데 서버마다 이름이 달라 diff 가 나는 것을 막는다 |
| 자주 바뀌는 값 분리 | 시퀀스 현재값은 `state/` 로 분리 | 구조 diff 에 섞이지 않게 |
| 칸 정렬 명시 | 문자 칸 DDL 에 `COLLATE` 를 항상 적는다 | 칸마다 원본 정렬 그대로 만든다(DB 기본 정렬과 다른 칸이 생겨도) |
| 모듈 SET 옵션 보존 | 모듈 파일 맨 앞에 원본 모듈의 `SET ANSI_NULLS`·`SET QUOTED_IDENTIFIER` 값을 적는다 | 모듈은 만들 때의 이 두 값을 저장해 실행 때 쓴다. 적지 않으면 import 연결의 값(pymssql 기본 ON)으로 바뀐다. 23302 에는 `QUOTED_IDENTIFIER OFF` 모듈이 3개 있다(실측) |

### 3-2. 데이터 파일

- **PK 해시 버킷**: 행이 많은 표(기본 5만 행 초과, 규칙 파일의 `bucket_over_rows`)는 PK 값의 해시로 16개 파일에 나눈다. 행 수로 나누면 한 행이 추가될 때 뒤쪽 파일 경계가 전부 밀린다. 해시로 나누면 새 행은 자기 버킷 파일 하나만 바꾼다. 파일 하나가 수십 MB 이하로 유지된다(`label` 41만 행 ≈ 버킷당 2.6만 행).
- **PK 없는 표**: 모든 칸 순서로 정렬해 쓴다. 행을 짝지을 키가 없으므로, DB 도구로 일부 반영할 때는 그 표를 통째로 바꿔야 한다. import 는 늘 전체라 상관없다. 일반 테이블 중 데이터가 있는 것은 1개뿐이다.
- **형식별 리터럴**

| 형식(실사용) | 원본에서 읽는 법 | 스크립트 모양 |
|---|---|---|
| nvarchar·nchar (15,412칸) | 그대로 | `N'…'` (`'` → `''`) · 줄바꿈 문자는 `NCHAR(10)` 이어붙임으로 바꿔 「행 하나 = 줄 하나」 유지 |
| varchar·char | 그대로 | `'…'` |
| datetime2 (1,781칸) | `CONVERT(varchar(40), 칸, 127)` | ISO 문자열. 파이썬 datetime 은 마이크로초까지라 100ns 가 잘리기 때문 |
| datetime·date | `CONVERT(varchar(30), 칸, 126)` | ISO 문자열 |
| decimal·numeric | Decimal | 지수 없는 숫자 |
| float | `repr()` | 왕복해도 같은 값 |
| varbinary | bytes | `0x…` |
| IDENTITY 칸이 있는 표(28개) | — | 파일 맨 앞뒤에 `SET IDENTITY_INSERT … ON/OFF` |
| NULL | — | `NULL` |

xml·geography·hierarchyid·sql_variant 는 두 DB 에 없다(실측).

### 3-3. 민감 데이터 — 실행 담당자가 맡는다 (§10 결정 1)

1434 기준 민감 칸이 있는 테이블은 백업 사본을 빼고 57개다(칸 이름 기준, 오탐 제거 후 · 전체 목록은 [HMP_테이블_데이터유형_분류.md](HMP_테이블_데이터유형_분류.md) §5). export 폴더는 백업으로 보관·전달되므로, 민감 값이 들어가면 폴더가 가는 곳마다 함께 간다. 실제 위험한 예는 아래와 같다.

| 종류 | 예 |
|---|---|
| 비밀값 | `datasource.db_password` · `auth_policy.jwt_secret_key` · `ai_llm_provider.api_key_encrypted` · `bi_datasource.password_enc` · `attendance_sync_config.credential_json` · `ci_deploy_target.credential_key` |
| 인증 정보 | `ACT_ID_USER.PWD_` · `*.password_hash` · `doc_share_link.share_token` · `collab_guest_session.session_token` |
| 개인정보 | `business_place.representative_rrno_enc`(주민번호 암호문) · `partner`(7.9만 행) · `partner_bank_account`(2만 행) · `partner_rrno_archive` · 이메일·전화 칸 |

규칙 파일(§5-2)로 고를 수 있게 한다.

| 처리 | export 결과 | import 때 |
|---|---|---|
| `omit` 칸 빼기 | 그 칸을 export 하지 않음 | 대상의 현재 값 유지 (새 행이면 NULL 또는 DEFAULT) |
| `hash` 해시로 바꾸기 | 값 대신 SHA-256 — 같은지만 비교할 수 있음 | 복원 불가 → 대상 값 유지 |
| `structure_only` 표 데이터 빼기 | 구조만 | 대상 데이터 유지 |
| 그대로 | 완전 백업 | 완전 복원. export 폴더 접근 권한이 곧 데이터 접근 권한이 된다 |

제안 기본값: **비밀값·인증 정보 칸은 `omit`**, 개인정보 표는 실행 담당자가 정한다.

**실행 담당자가 맡는 일** — export·import 를 실행하는 담당자가 민감 데이터도 담당한다. 도구는 규칙대로 거르고 알릴 뿐, 무엇이 민감한지 판단하지 않는다.

| 언제 | 실행 담당자가 하는 일 |
|---|---|
| 처음 (0단계) | 민감 칸 목록 확정 · 규칙 파일의 `omit`·`hash`·`structure_only`·`allow` 결정 |
| export 마다 | 보고서의 자동 omit 칸 · 미분류 표 경고를 보고 규칙 파일에 반영 · V1 민감 칸 검사가 실패한 export 는 쓰지 않음 |
| export 결과를 넘기기 전 | 민감 값이 들어가지 않았는지 확인 · 받는 곳에서 누가 볼 수 있는지 확인 |
| import 때 | `omit`·`hash` 칸은 대상 값이 유지되므로, 대상에 있어야 할 민감 값(예: 서버별 비밀번호)이 맞는지 확인 |

---

## 4. 명령과 흐름

| 명령 | 하는 일 | DB 에 쓰나 |
|---|---|---|
| `hmpdb export --config <설정.json> [--path <export 경로>] [--schema <스키마>]` | 스키마 **전체**(모든 객체 + 규칙에 따른 데이터)를 export 경로에 스크립트로 쓴다 | 아니오 |
| `hmpdb import --config <설정.json> [--path <export 경로>] [--target-schema <스키마>]` | export 경로의 스크립트로 대상 스키마를 **전체** 다시 만든다. 트랜잭션 하나로 실행하고, 실패하면 ROLLBACK 한다 | **예** |
| `hmpdb verify --config <설정.json> [--path <export 경로>] [--target-schema <스키마>]` | import 결과 확인(§6-3 V2)만 따로 실행한다 | 아니오 |

- **export 와 import 는 독립이다.** 각자 자기 설정 파일 하나로 실행하고, 서로의 상태에 기대지 않는다. import 가 아는 것은 export 경로의 파일(특히 `manifest.json`)뿐이다.
- **값을 정하는 순서**: 파라미터 → `--config` 로 준 JSON 설정 파일. 비밀번호는 설정의 비밀 공급자에서 읽는다(§5-1). 필요한 값이 어디에도 없으면 무엇이 없는지 알리고 멈춘다.
- **스키마 이름은 고정하지 않는다.** export 는 `--schema`(또는 설정의 `db.schema`), import 는 `--target-schema`(또는 설정의 `db.schema`)로 준다. 원본과 다른 이름으로 import 하면 정의 안의 스키마 이름을 같은 규칙으로 바꾼다(§5-3).
- 일부만 반영하려면: 사용자가 비교 도구로 export 결과를 비교하고, 필요한 객체 파일·데이터 줄을 DB 도구로 실행한다. 이 도구는 거들지 않는다.

예: 1434 의 HMP 를 export 하고, 다른 때에 23302 의 `hmp20` 스키마로 import

```text
hmpdb export --config D:\hmpdb-conf\export_sqlh-1434.json
hmpdb import --config D:\hmpdb-conf\import_devsrv-23302.json --target-schema hmp20
```

### 4-1. export 흐름

① DBMS 접속 정보 확인 → ② export 경로 확인 → ③ export → ④ export 결과 확인.
- 빨간 칸은 멈추는 곳으로, 종료 코드는 2 다.
- 노란 칸은 경고를 남기고 계속하는 곳으로, 경고가 있으면 종료 코드는 1 이다(§6-3).

```mermaid
flowchart TD
    S(["hmpdb export --config 설정.json [--path] [--schema]"]) --> C0

    subgraph SC1["① DBMS 접속 정보 확인"]
        C0["설정 읽기: 파라미터 → JSON 설정 파일<br/>host · port · database · schema · user · expectServer"] --> C1["비밀번호 읽기: 비밀 공급자<br/>지금은 JSON · 환경변수 · 입력 — 임시"]
        C1 --> C2["접속 · 읽기 전용 연결: SELECT 외 차단"]
        C2 --> C3{"정체 확인<br/>@@SERVERNAME·DB 이름 = expectServer·database<br/>SQL Server 2022(판 16) · 스키마 있음 · 읽기 권한 있음"}
    end
    C0 -->|"설정 파일 없음 · 값 빠짐"| X1["멈춤: 무엇이 안 맞는지 알림"]
    C1 -->|없음| X2["멈춤: 비밀번호 없음 안내"]
    C2 -->|"접속·로그인 실패"| X3["멈춤: 주소·포트·계정 확인 안내"]
    C3 -->|"다른 DB · 판 16 아님 · 스키마 없음 · 권한 없음"| X4["멈춤: 무엇이 안 맞는지 알림(없는 권한 포함)<br/>판 16 아님은 지원하지 않음"]

    C3 -->|통과| D1
    subgraph SC2["② export 경로 확인"]
        D1["경로 결정: --path → 설정의 path"] --> D2{"폴더를 만들 수 있고 쓸 수 있음?"}
        D2 -->|예| D3{"manifest.json 이 이미 있음?"}
    end
    D1 -->|"경로 없음"| X5["멈춤: --path 또는 설정 안내"]
    D2 -->|아니오| X6["멈춤: 쓰기 불가"]
    D3 -->|"있음: 다른 DB·스키마의 export"| X7["멈춤: 다른 export 를 덮지 않음"]
    D3 -->|"없음 · 같은 DB·스키마"| E1

    subgraph SC3["③ export — 항상 스키마 전체"]
        E1["규칙 파일 읽기 · 카탈로그 → 객체 모델<br/>표 처리: types_file → 패턴 → 미분류<br/>칸: omit → hash → allow → 자동 omit"] --> E2["파일 쓰기 · 결정적 출력<br/>schema/ · data/ · state/ · manifest.json 검증 기준값<br/>이번에 만들지 않은 이전 파일은 지움"]
    end

    E1 -->|"오류(권한 부족 포함) · 예외"| X9["멈춤: 오류내용 표시 · 종료<br/>manifest 에 실패 기록 · import 도 거부함"]
    E2 -->|"오류(권한 부족 포함) · 예외"| X9
    E2 --> V1
    subgraph SC4["④ export 결과 확인 — V1"]
        V1{"표 건수 · 객체 수 · 모듈 정의 해시<br/>민감 칸: omit 값 없음 · hash 는 해시만"}
        V1 -->|"표 건수 다름"| R1["그 표만 다시 읽기 · 최대 2회"]
        R1 -->|"여전히 다름: 변동"| K
        R1 -->|일치| K
        R1 -->|"오류(권한 부족 포함) · 예외"| X9
        V1 -->|일치| K["V1 결과·경고를 보고서·manifest 에 기록<br/>미분류 표 · 자동 omit 칸 · 변동 · 목록에만 있는 표"]
    end
    V1 -->|"오류(권한 부족 포함) · 예외"| X9
    V1 -->|"객체 수·모듈 해시·민감 칸 불일치"| X8["멈춤: manifest 에 V1 실패 기록<br/>이 export 는 쓰지 말 것 · import 도 거부함"]
    K --> END(["끝: 종료 코드 0, 경고 있으면 1"])

    classDef stop fill:#fde2e2,stroke:#c0392b,color:#000
    classDef warn fill:#fff4cc,stroke:#b7950b,color:#000
    class X1,X2,X3,X4,X5,X6,X7,X8,X9 stop
    class K warn
```

### 4-2. import 흐름 — 항상 전체 · 실패하면 rollback

① DBMS 접속 정보 확인 → ② import 경로 확인 → ③ import → ④ import 결과 확인.
- import 는 export 경로의 스크립트로 대상 스키마를 전체 다시 만든다. 일부 반영은 이 도구가 아니라 DB 도구로 한다.
- ③ 의 `BEGIN TRANSACTION` 부터 ④ 까지가 **트랜잭션 하나**다. 그 사이 SQL 오류·프로그램 예외·연결 끊김·중단(Ctrl+C)·④ 의 불일치가 나면 ROLLBACK 해서 대상은 import 전 그대로 남는다(§6-2).
- 규칙상 export 하지 않은 대상 데이터(구조만 표의 데이터, omit·hash 칸 값)와 `keepRows` 행 · exclude 표 · 대상 고유 객체는 유지한다(§6-1).
- 모듈은 DROP 하지 않고 `CREATE OR ALTER` 로 바꾼다(형식이 바뀐 모듈만 DROP 후 CREATE).
- 객체에 걸린 권한(GRANT·DENY)은 export·import·검증하지 않는다. 다시 만든 객체의 권한은 import 뒤 DBA·실행 담당자가 다시 준다(§0 · §6-1).
- 빨간 칸은 멈추는 곳으로, 종료 코드는 2 다. 노란 칸은 경고 후 계속이며, 종료 코드는 1 이다.

```mermaid
flowchart TD
    S(["hmpdb import --config 설정.json [--path] [--target-schema]"]) --> C0

    subgraph SC1["① DBMS 접속 정보 확인"]
        C0["설정 읽기 · 비밀번호 읽기 · 접속<br/>export ① 과 같음"] --> C2{"정체 확인 · 설정에 allowWrite: true ?<br/>권한: 스키마 있으면 스키마 ALTER·SELECT·INSERT·UPDATE·DELETE<br/>없으면 DB 의 CREATE SCHEMA<br/>(전체는 §5-3 표)"}
        C2 -->|통과| C3{"대상 확인<br/>SQL Server 2022(판 16) · 서버·DB 정렬 = 원본<br/>호환성 수준"}
    end
    C0 -->|"설정·비밀번호·접속 실패"| X1["멈춤: export 와 같은 안내"]
    C2 -->|"다른 DB · allowWrite 아님 · 권한 없음"| X2["멈춤: 쓰기 대상 아님 · 없는 권한 알림"]
    C3 -->|"판 16 아님 · 정렬 다름"| X3["멈춤: 지원하지 않음 · 무엇이 안 맞는지 알림"]
    C3 -->|"호환성 수준 낮음"| W1["경고 후 계속"]

    C3 -->|통과| P1
    W1 --> P1
    subgraph SC2["② import 경로 확인"]
        P1{"경로: --path → 설정의 path<br/>폴더 · manifest.json 있음?"} -->|있음| P2{"manifest 의 V1 결과 = 통과·변동 ?"}
        P2 -->|예| P3{"파일 해시 = manifest 값 ?<br/>손상·손으로 고친 파일 확인"}
        P3 -->|같음| P4["대상 스키마 이름 결정<br/>--target-schema → 설정 → 원본 스키마 이름<br/>다르면 정의 안의 스키마 이름을 바꿈"]
    end
    P1 -->|없음| X4["멈춤: export 경로 아님"]
    P2 -->|"실패·없음"| X5["멈춤: 실패한 export 는 import 하지 않음"]
    P3 -->|다름| X6["멈춤: 바뀐 파일 목록 알림"]

    P4 --> F1
    subgraph SC3["③ import — 트랜잭션 하나로 전체 재구성"]
        F1[/"대상 DB 이름 직접 입력해 확인"/] -->|일치| F2{"용량 확인<br/>import 파일 크기 ≤ 대상 파일 빈 공간 ·<br/>디스크 빈 공간 확인됨 ?"}
        F2 -->|예| F3["preExport: 설정에 폴더가 있으면<br/>대상의 현재 스키마를 그 폴더에 export"]
        F2 -->|"아니오 · 디스크 빈 공간 확인 못함"| W2["경고 후 계속<br/>import 파일 크기 · 대상 용량 보고"]
        W2 --> F3
        F3 --> F4["BEGIN TRANSACTION"]
        F4 --> F5["보관: 임시 표 #hold<br/>바뀌는 structure_only 표 데이터 · omit·hash 칸 값 · keepRows 행"]
        F5 --> F6["다시 만들 표 등 DROP · 의존 역순 · 모듈은 형식이 바뀐 것만 DROP<br/>exclude 표 · 대상 고유 객체는 남김(기본)"]
        F6 --> F7["schema → data → 보관 값 되돌림 → FK<br/>→ 모듈 CREATE OR ALTER → state"]
    end
    F1 -->|"다름 · 입력 없음"| X7["멈춤: 확인 안 됨 · 쓰지 않음"]
    F2 -->|"오류(권한 부족 포함 · 디스크 빈 공간 조회의 300·297 제외)"| X9
    F3 -->|"실패(권한 부족 포함)"| X9["멈춤: 오류내용 표시 · 쓰지 않음"]
    F5 -->|"오류(권한 부족 포함) · 예외 · 끊김 · 중단"| RB
    F6 -->|"오류(권한 부족 포함) · 예외 · 끊김 · 중단"| RB
    F7 -->|"오류(권한·공간 부족 포함) · 예외 · 끊김 · 중단"| RB

    F7 --> V2
    subgraph SC4["④ import 결과 확인 — V2 · 트랜잭션 안"]
        V2{"manifest 와 비교<br/>객체 수 · 객체 해시 · 모듈 해시·줄 수·SET 옵션<br/>표 건수·체크섬 · 시퀀스 ≥ 원본<br/>규칙상 차이는 따로 셈"}
    end
    V2 -->|불일치| RB["ROLLBACK<br/>대상은 import 전 그대로"]
    V2 -->|"오류(권한 부족 포함) · 예외 · 끊김 · 중단"| RB
    V2 -->|"완전 일치 · 규칙상 차이 · 경고만"| CM["COMMIT"]
    CM --> OK(["종료 코드 0, 규칙상 차이·경고 있으면 1 · 보고서"])
    RB --> NG(["종료 코드 2 · 화면·보고서: 실패 위치·오류내용·불일치 목록"])

    classDef stop fill:#fde2e2,stroke:#c0392b,color:#000
    classDef warn fill:#fff4cc,stroke:#b7950b,color:#000
    class X1,X2,X3,X4,X5,X6,X7,X9,RB,NG stop
    class W1,W2 warn
```

---

## 5. 설정 파일과 규칙 파일

| 파일 | 담는 것 | 어디에 |
|---|---|---|
| 설정 JSON (§5-1) | 접속 정보 · 비밀번호(임시) · 작업 경로 · import 보존 규칙 | 작업하는 PC. export 폴더에 넣지 않음 |
| 규칙 파일 (§5-2) | 표 처리 · 칸 처리(민감 칸) | 어디든 (설정의 `rules` 로 경로 지정) |
| 표 유형 목록 CSV | 표 → 유형 (`table,type_code`) | 규칙 파일과 같은 폴더 |

### 5-1. 설정 JSON — 임시 구성

작업마다 설정 파일 하나를 `--config` 로 준다. export 용과 import 용은 따로 만든다. 접속 정보와 작업 경로를 코드에 넣지 않으므로, 어느 PC·어느 DB 에서든 같은 프로그램을 쓴다.

```json
{
  "db": {
    "host": "192.168.1.170", "port": 1434, "database": "ERP", "schema": "HMP",
    "user": "hmp", "expectServer": "sql-h"
  },
  "secret": { "provider": "json", "password": "<비밀번호>" },
  "path": "D:\\backup\\hmp-schema\\sqlh-1434-ERP\\HMP",
  "rules": "D:\\backup\\hmp-schema\\rules\\HMP.rules.yml"
}
```

```json
{
  "db": {
    "host": "192.168.1.21", "port": 23302, "database": "ERPH202611A", "schema": "hmp20",
    "user": "hmp", "expectServer": "VPC033\\MSSQL2022DEV"
  },
  "secret": { "provider": "env", "ref": "HMPDB_PW_23302" },
  "path": "D:\\backup\\hmp-schema\\sqlh-1434-ERP\\HMP",
  "import": {
    "allowWrite": true,
    "preExport": "D:\\backup\\hmpdb-pre-import",
    "keepRows": [ { "table": "datasource", "where": "profile = 'local'" } ],
    "dropTargetOnlyObjects": false
  }
}
```

| 키 | 뜻 |
|---|---|
| `db.*` | 접속 주소 · DB · 스키마 · 계정. `expectServer` 는 접속한 서버의 `@@SERVERNAME` 이 이 값과 다르면 멈추게 한다 |
| `secret` | 비밀번호를 어디서 읽을지(아래) |
| `path` | export 는 쓸 곳, import 는 읽을 곳. `--path` 로 덮어씀 |
| `rules` | export 의 규칙 파일(§5-2). import 에는 필요 없다 — 무엇을 export 했는지는 manifest 에 있다 |
| `reportPath` | import·verify 보고서를 쓸 폴더(선택). 없으면 실행한 현재 폴더의 `report\` (§6-3) |
| `import.allowWrite` | `true` 일 때만 그 DB 에 import 한다. 없으면 쓰지 않는다. 어느 DB·스키마에 쓸지는 실행 담당자가 판단해 그 설정에만 적는다(§6-2). `192.168.1.170:1434` / `ERP` 에는 주지 않는다(§8-2) |
| `import.preExport` | import 직전에 대상의 현재 스키마를 export 할 폴더. 둘지는 실행 담당자가 판단한다. 없으면 건너뛴다(§6-2) |
| `import.keepRows` | 대상에서 덮지 않을 행. 예: `HMP.datasource` 의 local 행은 DB 마다 자기 서버를 가리키므로, 1434 의 export 를 23302 에 import 할 때 지정하지 않으면 23302 의 행이 원본 행으로 덮인다 |
| `import.dropTargetOnlyObjects` | 원본에 없는 대상 고유 객체를 지울지. 기본 `false`(남기고 보고) |

**비밀번호 — 비밀 공급자**

- 프로그램은 비밀번호를 「비밀 공급자」 한 곳에서만 읽는다(`secrets.py`). 공급자만 바꾸면 나머지 코드는 그대로다.
- 지금 쓸 수 있는 공급자(임시):

| `provider` | 읽는 곳 | 비고 |
|---|---|---|
| `json` | 설정 파일의 `secret.password` | **임시**. 가장 간단하지만 파일이 새면 비밀번호도 샌다 |
| `env` | `secret.ref` 이름의 환경변수 | 파일에 비밀번호가 남지 않음 |
| `prompt` | 실행할 때 입력 | 실행 중에 사람이 입력해야 함 |

- **비밀 저장소가 정해지면**(1Password · Proton Pass · Vaultwarden 등, §10 결정 10) 그 공급자를 하나 더 만든다. 설정에는 `"secret": { "provider": "1password", "ref": "op://<보관함>/<항목>/password" }` 처럼 저장소 안 항목의 참조만 남긴다. 그때 접속 정보(`db.*`)도 저장소 항목으로 옮기고 설정 JSON 에는 참조와 작업 경로만 남길 수 있다. JSON 설정 파일은 그 전까지 쓰는 임시 구성이다.
- 지금의 안전장치:
  - 비밀번호는 로그·보고서·manifest 어디에도 쓰지 않는다.
  - 설정 파일은 그 Windows 사용자만 읽을 수 있게 둔다(README 에 방법 안내).

### 5-2. 규칙 파일 — 표·칸 처리 (export)

```yaml
tables:
  types_file: HMP.table_types.csv           # 표 → 유형 목록 (table,type_code). 규칙 파일 기준 상대 경로. 분류 문서 CSV 에서 한 번 만들고 이후 실행 담당자가 관리
  type_action:                              # 유형 → 처리 (data = 구조+데이터)
    { REF: data, CONF: data, DEF: data, ORG: data, BIZ: data, KNOW: data, DEV: data, TDEF: data,
      LOG: structure_only, RUN: structure_only, TEST: structure_only, BAK: exclude }
  patterns:                                 # 목록에 없는 표에만, 위에서부터 먼저 맞는 것
    - { match: ["_bak_*", "bak_*", "zz_bak_*", "*_bak_*", "_legacy_*"], type: BAK }
    - { match: ["log_*", "*_log", "ACT_HI_*", "ACT_EVT_LOG"], type: LOG }
    - { match: ["ACT_RU_*", "FLW_RU_*"], type: RUN }
  unclassified:                             # 목록·패턴 어디에도 없는 표 (결정 9)
    action: data                            # 구조+데이터
    max_rows: 50000                         # 넘으면 structure_only
  bucket_over_rows: 50000
columns:
  omit: ["datasource.db_password", "auth_policy.jwt_secret_key", "*.password_hash"]
  hash: []                                  # §3-3 hash 처리 칸 (값 대신 SHA-256 · 같은지만 비교 · import 때 대상 값 유지)
  auto_omit_patterns:                       # omit·hash·allow 에 없는 칸 중 이름이 걸리면 자동 omit + 경고
    ["(?i)passw", "(?i)secret", "(?i)api_?key", "(?i)credential_(json|config|key)", "(?i)private_key|key_pem",
     "(?i)(^|_)token(_value|_data)?_?$", "(?i)rrno", "(?i)account_no", "(?i)birth_date",
     "(?i)phone|mobile$|tel_no", "(?i)email", "(?i)representative_address"]
  allow: ["security_policy.password_*", "http_policy.cors_allow_credentials", "service.mobile_mode"]  # 오탐 — 자동 omit 하지 않음
```

**표 처리를 정하는 순서** — export 때마다 Python 이 규칙 파일만 보고 결정적으로 정한다. AI 나 사람의 판단은 실행 중에 끼지 않는다.

1. `types_file` 목록에 있으면 그 유형의 `type_action`.
2. 없으면 `patterns` 를 위에서부터 맞춰 본다. 패턴은 이름만으로 확실한 것만 둔다. `*_history`·`test_*` 는 넣지 않는다 — `approval_line_history`(결재 이력, 업무 데이터)나 `test_scenario`(시험 정의)처럼 데이터를 보관해야 하는 표가 걸리기 때문이다.
3. 그래도 없으면 **미분류**다.
   - 행 수가 `max_rows`(5만) 이하이면 **구조+데이터**로 export 한다.
   - 5만을 넘으면 **구조만** export 한다. 새로 생긴 큰 표는 대개 로그성이기 때문이다(§1-2).
   - 미분류 표가 커져 5만을 넘으면 그 export 에서 데이터 파일이 빠진다.
4. 칸은 모든 표에 같은 규칙을 쓴다. 순서는 `omit` → `hash` → `allow` → 자동 omit 이다. `omit` 에 있으면 뺀다. `hash` 에 있으면 해시로 바꾼다. `omit`·`hash`·`allow` 어디에도 없는데 `auto_omit_patterns` 에 걸리면 **자동 omit** 하고 경고한다. 이미 분류된 표에 새로 생긴 민감 칸도 이렇게 걸러진다.
5. 경고(§6-3 V1)를 본 실행 담당자가 `types_file` 에 한 줄을 넣거나 `allow` 에 오탐을 넣으면 다음 export 부터 반영된다. 새 표를 어떤 유형으로 볼지 Claude 에게 물어 정하는 것은 이 규칙 파일 수정을 돕는 일이다. export 실행 경로에는 들어가지 않는다.

- `types_file` 은 같은 스키마를 쓰는 DB 들이 함께 쓴다. 목록에만 있고 DB 에 없는 표는 보고서에 「목록에만 있음」으로 알린다.
- 앱 의미는 도구가 판단하지 않는다. 덮으면 안 되는 대상 행은 사용자가 import 설정의 `keepRows` 로 지정한다(§5-1).
- 표마다 정한 처리(`data`·`structure_only`·`exclude`)와 omit·hash 칸 목록은 manifest 에 남는다. import 는 그것을 보고 무엇을 유지할지 정한다(§6-1).

### 5-3. 다른 DB · 다른 이름의 스키마 · 호환성

이 도구는 다른 컴퓨터의 DB 와 스키마를 맞추는 데 쓴다. 그래서 대상을 두 DB 로 한정하지 않는다. 다른 PC·서버의 SQL Server 2022 DB 도 설정 JSON 만 만들면 export·import 한다. 코드에는 특정 DB 의 주소·이름을 넣지 않는다.

**지원하는 대상은 SQL Server 2022(버전 16)뿐이다**(결정 12). 판이 다르거나 정렬이 원본과 다른 대상은 지금은 고려하지 않는다. 그런 대상은 export·import ① 에서 「지원하지 않음」으로 알리고 멈춘다.

**처음 쓰는 DB 확인** — 설정을 만들 때 `expectServer` 에 넣을 값은 SSMS 등에서 `SELECT @@SERVERNAME` 으로 확인한다. 잘못 넣으면 접속 단계에서 멈추므로 다른 DB 를 덮을 수 없다.

**대상 확인** — export ① 은 원본의 판과 읽기 권한을, import ① 은 원본(manifest)과 대상을 비교한다.

| 검사 | 기준 | 다르면 |
|---|---|---|
| SQL Server 판 | SQL Server 2022(버전 16) — export 의 원본과 import 의 대상 모두 | 멈춤 (지원하지 않음) |
| 정렬 | 대상의 서버(tempdb) 정렬과 DB 기본 정렬이 원본과 같음 | 멈춤 (지원하지 않음) |
| 호환성 수준 | 대상 DB 호환성 수준 ≥ 원본 | 경고 (모듈이 쓰는 함수·문법이 대상에서 안 될 수 있음 — 실행 중 실패하면 전체 ROLLBACK) |
| 권한 (원본) — export | 스키마의 SELECT · VIEW DEFINITION (표 데이터와 객체 정의를 읽으므로) | 멈춤 (무엇이 없는지 알림) |
| 권한 (대상) — 스키마가 있을 때 | 스키마 ALTER · 스키마의 SELECT·INSERT·UPDATE·DELETE(데이터 넣기·보관·되돌림·V2) · DB 의 CREATE TABLE/VIEW/FUNCTION/PROCEDURE/TYPE · 스키마의 CREATE SEQUENCE | 멈춤 (무엇이 없는지 알림) |
| 권한 (대상) — 스키마가 없을 때 | DB 의 CREATE SCHEMA · DB 의 CREATE TABLE/VIEW/FUNCTION/PROCEDURE/TYPE (스키마 권한은 스키마가 없으면 확인할 수 없으므로 따로 본다) | 멈춤 (무엇이 없는지 알림) |
| 권한 (대상) — 다른 스키마와 이어진 경우 | 다른 스키마의 표가 다시 만들 표를 FK 로 가리키면 그 표의 ALTER. 원본 표의 FK 가 다른 스키마의 표를 가리키면 그 표의 REFERENCES | 멈춤 (무엇이 없는지 알림). 지금 두 DB 에는 스키마를 넘는 FK·의존이 없다(실측) |

**권한 부족 오류는 오류내용을 표시하고 종료한다.** 위 권한 검사를 지나도, 실행 중에 도구 계정의 권한이 모자라 SQL Server 가 오류를 낼 수 있다.
- **무엇을 권한 부족으로 보나**: SQL Server 오류 번호 229(객체 권한 거부) · 230(칸 권한 거부) · 262(DB 의 CREATE 권한 거부) · 297·300·15247(이 작업을 할 권한 없음) · 2760(스키마가 없거나 쓸 권한 없음) · 3701·15151(객체가 없거나 권한 없음) · 1088(`SET IDENTITY_INSERT` 대상이 없거나 권한 없음) · 4902(`ALTER TABLE` 대상이 없거나 권한 없음). 서버 상태 보기 권한이 필요한 조회는 300 과 297 이 함께 나므로 둘 다 권한 부족으로 본다.
- **표시하는 것**: 「권한 부족」 표시와 함께 오류 번호 · SQL Server 메시지 원문 · 실패한 파일·문장 · 대상 객체. 화면과 보고서에 같이 적는다.
- **종료**: 남은 단계를 하지 않고 종료한다(종료 코드 2).
  - import 는 트랜잭션 안이면 ROLLBACK 한 뒤 종료하므로 대상은 import 전 그대로다(§6-2). preExport 중이면 쓰지 않고 종료한다.
  - export 는 그 자리에서 멈추고 manifest 에 실패로 기록한다. 그 export 는 import 가 거부한다(§4-2 ②).
- **예외**: import 전 용량 확인에서 디스크 빈 공간 조회가 오류 300·297 을 내는 것은 종료하지 않는다. 「디스크 여유는 확인하지 못함」 경고로 남기고 계속한다(§6-2).

**다른 이름의 스키마로** — `--target-schema <이름>`(또는 import 설정의 `db.schema`)이 원본 스키마 이름과 다르면, 그 이름으로 만든다. 모듈 정의 안의 `[HMP].` 같은 스키마 이름도 같은 규칙으로 바꾼다. 검증(§6-3)의 해시 비교도 같은 규칙으로 바꾼 뒤 한다. 대상 스키마가 없으면 새로 만든다(DB 의 CREATE SCHEMA 권한이 필요하다).
- **바꾸는 규칙**: 문자열 리터럴과 주석은 건드리지 않고, 식별자(`[HMP]` · `HMP`)만 토큰 단위로 바꾼다. 원본 스키마 이름의 대소문자를 구분해 비교한다.
  - 두 DB 의 모듈 5개에는 `SESSION_CONTEXT(N'hmp.lang')` 같은 키 문자열이 있다(실측). 대소문자를 무시하고 문자열까지 바꾸면 이 키가 `hmp20.lang` 이 된다. 그러면 함수가 오류 없이 기본값만 돌려주고, V2 도 같은 규칙으로 바꿔 비교하므로 잡지 못한다.
- **바꾼 뒤 확인**: 바꾼 정의에 원본 스키마 이름을 가리키는 식별자가 남아 있으면 멈춘다. 남아 있으면 새 스키마의 모듈이 원본 스키마의 객체를 조용히 가리키기 때문이다.

**도구가 읽는 카탈로그** — 접속 계정의 권한에 따라 결과가 조용히 달라지지 않게 정한다.
- **의존 관계**는 `sys.dm_sql_referenced_entities` 로 객체마다 읽는다. 이것은 참조하는 객체의 VIEW DEFINITION 만 있으면 된다(스키마 소유자인 hmp 는 가능). 칸 단위 의존을 풀지 못하면 오류 2020 을 내므로, 그때는 객체 수준 행만 쓴다.
- `sys.sql_expression_dependencies` 는 쓰지 않는다. DB 수준 VIEW DEFINITION 이 없으면 **오류 없이 0행**을 돌려준다. hmp 계정이 그렇다(실측). 이것으로 순서를 정하면 「의존 없음」으로 보고 모듈을 잘못된 순서로 만들게 된다.
- 의존 순서는 export 때 원본에서 구해 manifest 에 남긴다. 표의 DEFAULT·CHECK 가 함수를 부르면 그 함수를 표보다 먼저 만든다.

**두 DB 실측 (2026-12-09, hmp 계정 읽기 전용 조회)**

| 항목 | 1434 / ERP | 23302 / ERPH202611A |
|---|---|---|
| 판 · 호환성 수준 | SQL Server 2022 (16.0.4295.3) · 160 | SQL Server 2022 (16.0.1000.6) · 160 |
| 정렬 | 서버·tempdb·DB·모든 문자 칸(16,727칸) `SQL_Latin1_General_CP1_CI_AS` | 같음 (15,580칸) |
| hmp 계정 | HMP 스키마 소유자(CONTROL) · db_datareader·db_datawriter · DB 의 CREATE TABLE/VIEW/FUNCTION/PROCEDURE/TYPE/SYNONYM. **없는 것**: CREATE SCHEMA · DB 수준 VIEW DEFINITION · 서버 상태 보기(VIEW SERVER PERFORMANCE STATE) | 같음 |
| 객체 권한 | `vplus40` 에게 준 GRANT 13건 — 모듈 4개(`fn_code_name` EXECUTE · `fn_code`·`fn_code_group`·`v_code` SELECT) · 표 3개(`mock_kakao_send`·`mock_push_send`·`mock_sms_send` 의 SELECT·INSERT·UPDATE) | 같음 |
| 모듈 SET 옵션 | 모두 ON | `QUOTED_IDENTIFIER OFF` 3개(`fn_code_name`·`v_code`·`fn_code_group`, 본문에 큰따옴표 없음) |

두 DB 모두 SQL Server 2022 이고 정렬이 같으므로 지원 대상이다. 권한은 두 DB 의 차이가 아니라 hmp 계정에 없는 권한(CREATE SCHEMA · DB 수준 VIEW DEFINITION · 서버 상태 보기) 때문에 위와 §6-2 처럼 정했다.

**따로 쌓여 온 DB 에 처음 import 할 때** — import 는 전체 재구성이라, 키가 같은 행은 원본 값으로, 대상에만 있는 `data` 표 행은 없어진다. 그래서 처음에는 대상도 먼저 export 해서 원본 export 와 비교하고, 지켜야 할 행을 `keepRows` 에 넣은 뒤 import 한다.

---

## 6. import 와 검증

### 6-1. 전체 import — 무엇을 다시 만들고 무엇을 남기나

원본 export 에 있는 객체를 통째로 다시 만든다. 다만 규칙상 export 하지 않은 것은 §3-3 약속대로 대상 것을 남긴다. 무엇을 export 하지 않았는지는 manifest 의 표별 처리·칸 목록으로 안다.

| 대상에 있는 것 | 처리 |
|---|---|
| `data` 표 | 다시 만들고 export 한 행을 넣는다. 대상에만 있던 행은 없어진다(`keepRows` 제외) |
| `data` 표의 `omit`·`hash` 칸 값 | PK 로 보관했다가 다시 만든 표에 되돌려 넣는다. 새 행은 NULL 또는 DEFAULT. PK 없는 표는 짝지을 수 없으므로 NULL/DEFAULT 로 두고 보고한다 |
| `keepRows` 행 | 보관했다가 data 를 넣은 뒤 되돌려 넣는다(원본 행보다 우선) |
| `structure_only` 표 | 구조가 원본과 같으면 그대로 둔다(데이터 유지). 다르면 데이터를 보관했다가, 다시 만든 뒤 같은 이름의 칸만 되돌려 넣는다 |
| `exclude` 표(백업 사본 등) | 지우지 않는다. manifest 에 없으므로 검증에서도 빼고 센다 |
| 원본에 없는 대상 고유 객체 | `dropTargetOnlyObjects: false`(기본)면 지우지 않고 보고. `true` 면 지운다 |
| 남기는 객체(대상 고유 객체 · DROP 하지 않는 모듈)가 다시 만들 객체를 가리키는 FK·SCHEMABINDING | 먼저 떼어 두고, 다시 만든 뒤 붙인다. 못 붙이면 실패 → ROLLBACK |
| 원본에도 있는 모듈(뷰·함수·프로시저) | **DROP 하지 않고** `CREATE OR ALTER` 로 바꾼다. ALTER 는 객체에 걸린 권한을 그대로 두기 때문이다. 형식이 바뀐 모듈(예: 스칼라 함수 ↔ 표 함수)만 DROP 후 CREATE 한다 |
| 객체에 걸린 권한(GRANT·DENY) | 다루지 않는다. 다시 만든 객체(표·형식 바뀐 모듈 등)의 권한은 없어지고, ALTER 로 남긴 모듈의 권한은 대상의 것이 그대로 남는다. 다른 사용자가 쓸 수 있게 권한을 다시 주는 일은 DBA·실행 담당자 책임이다(§0) |

- **의존 순서**는 manifest 의 의존 순서를 쓴다(§5-3 도구가 읽는 카탈로그).

**순서**(모두 한 트랜잭션 안, §6-2): ① 보관(임시 표 `#hold_<표>`) → ② 떼어 둘 FK·SCHEMABINDING 떼기, 다시 만들 표 등을 의존 역순으로 DROP(모듈은 DROP 하지 않음 · 형식이 바뀐 모듈만 DROP) → ③ `schema`(표 파일에 인덱스 포함 · DEFAULT·CHECK 가 부르는 함수는 표보다 먼저) → ④ `data` → ⑤ 보관 값 되돌림 → ⑥ `foreign_keys`, 떼어 둔 FK 다시 붙임 → ⑦ 모듈 `CREATE OR ALTER`(의존 순서 · 모듈마다 원본 SET 옵션 · 떼어 둔 SCHEMABINDING 포함) → ⑧ `state`(시퀀스 현재값을 원본 값 이상으로) → ⑨ V2 검증(§6-3) → COMMIT.

### 6-2. 실패하면 rollback

**import 는 트랜잭션 하나다.** 대상은 「원본과 같아진 상태」 아니면 「import 전 그대로」 둘 중 하나로만 남는다.

| 무엇이 | 어떻게 |
|---|---|
| 실행 중 오류 (SQL 오류 · 제약 위반 · 호환성 수준이 지원하지 않는 문법 · 공간 부족(오류 9002·1105) · 권한 부족(§5-3) 등) | 즉시 `ROLLBACK`. 화면과 보고서에 실패한 파일·문장·대상 객체·오류 번호·메시지를 적는다(권한 부족이면 「권한 부족」으로 표시). 종료 코드 2 |
| 프로그램 예외 (Python 예외 · 파일 읽기·인코딩 오류 · 메모리 부족 등) | 예외를 잡는 즉시 `ROLLBACK` 후 종료. 보고서에 예외 내용. 종료 코드 2. COMMIT 은 V2 가 끝난 맨 마지막에 한 번만 하고, 그 뒤에는 DB 에 쓰지 않는다 |
| V2 검증 불일치 (§6-3) | COMMIT 하지 않고 `ROLLBACK`. 보고서에 불일치 목록. 종료 코드 2 |
| 연결 끊김 · 프로그램 강제 종료 · PC 꺼짐 | 커밋되지 않은 트랜잭션이므로 SQL Server 가 스스로 되돌린다. 다음 실행 때 보고서가 없으면 「끝나지 않은 import」로 안내 |
| 사람이 중단 (Ctrl+C) | `ROLLBACK` 후 종료. 보고서에 중단 위치. 종료 코드 2 |

- **트랜잭션으로 되돌릴 수 있는 범위**: SQL Server 는 표·뷰·함수·프로시저·트리거·시퀀스·스키마의 CREATE·ALTER·DROP 과 데이터 변경을 트랜잭션 안에서 되돌린다. 트랜잭션 안에서 쓸 수 없는 문장(전체 텍스트 인덱스 등)이 export 에 있으면 import ②(§4-2 경로 확인)에서 멈춘다. 0단계에서 두 DB 에 그런 객체가 있는지 확인한다.
- **보관은 임시 표(`#hold_*`)에 한다.** 연결이 끝나면 사라지고, ROLLBACK 해도 대상에 찌꺼기가 남지 않는다.
- **import 전 확인(③ 의 BEGIN 앞) — 용량은 확인해 경고만 하고 멈추지 않는다**
  - **import 파일 크기와 대상 DB 용량**
    - **왜 필요한가**:
      - 복구 모델이 SIMPLE 이어도, 열린 트랜잭션 하나가 쓰는 로그는 COMMIT 전까지 비워지지 않는다.
      - 트랜잭션 안에서 DROP 한 표의 공간도 COMMIT 전에는 다시 쓸 수 없다. 그래서 새로 넣는 데이터만큼 데이터 파일에도 빈 공간이 있어야 한다.
    - **import 파일 크기**: export 폴더는 도구와 같은 PC 에 있으므로, import 할 파일(`schema/`·`data/`·`state/`)의 크기를 그대로 잰다. 합계와 큰 표 순서 목록을 보고서에 적는다.
    - **hmp 계정으로 볼 수 있는 것**(2026-12-09 실측):
      - 대상 DB: `sys.database_files` 와 `FILEPROPERTY(…,'SpaceUsed')` 로 로그·데이터 파일의 크기·사용량·최대 크기·증가 단위. 그래서 **파일 안 빈 공간**과 **최대 크기까지 늘 수 있는 양**을 구할 수 있다.
      - tempdb: `tempdb.sys.database_files` 로 파일 크기·최대 크기·증가 단위만. 사용량은 볼 수 없다.
    - **hmp 계정으로 볼 수 없는 것**:
      - **디스크 빈 공간**: `sys.dm_os_volume_stats` 는 오류 297(권한 없음 — pymssql 이 넘기는 번호, 두 DB 실측. SQL Server 는 300 을 함께 낼 수 있다)이 나고, `xp_fixeddrives` 는 빈 결과를 돌려준다.
      - tempdb 사용량(`sys.dm_db_file_space_usage`)과 로그 사용량 DMV(`sys.dm_db_log_space_usage`): 오류 297.
      - 이것들은 서버 상태 보기 권한(2022 는 VIEW SERVER PERFORMANCE STATE)이 있어야 보인다.
      - 대상 서버는 도구를 실행하는 PC 와 다른 컴퓨터일 수 있으므로, 도구가 운영체제에서 대상 디스크를 직접 볼 수도 없다.
    - **경고**: 아래 중 하나라도 해당하면 import 파일 크기와 대상 용량을 나란히 적어 경고하고 계속한다(종료 코드 1, §6-3). 멈추지 않는다.
      - import 파일 크기가 대상 데이터 파일 안 빈 공간이나 로그 파일 안 빈 공간보다 크다(파일이 늘어나야 들어간다).
      - import 파일 크기가 최대 크기까지 늘 수 있는 양보다 크다.
      - 디스크 빈 공간을 확인하지 못했다. 서버 상태 보기 권한이 있을 때만 디스크 빈 공간을 읽어 함께 비교한다. 이 조회의 오류 300·297 은 권한 부족 오류지만 종료하지 않는다(§5-3 의 예외).
    - 경고에는 tempdb 파일 크기·최대 크기도 함께 적는다. import 파일 크기는 필요량의 어림값이다(SQL 텍스트 크기와 실제 로그·데이터 증가량의 차이는 T9 에서 잰다).
    - **실행 담당자가 할 일**: 경고를 보고 대상 서버의 디스크 여유를 확인한다. 확인하지 않고 진행해 공간이 모자라 실패한 것은 실행 담당자 책임이다(§0).
    - **공간이 모자라 실패하면 ROLLBACK 한다.** import 중 로그 가득 참(오류 9002)이나 파일 그룹 공간 부족(오류 1105)이 나면, 다른 실행 중 오류와 같이 즉시 ROLLBACK 하고 종료 코드 2 로 끝난다(위 표). 대상은 import 전 그대로 남는다. 다만 늘어난 데이터·로그 파일 크기는 줄어들지 않고 남는다.
    - **실측(2026-12-09)**:
      - 로그 파일: 두 DB 모두 2,184MB 이고 사용량은 수십 MB 다. 파일 안에 약 2.1GB 가 비어 있고, 최대 크기는 2TB, 64MB 씩 늘어난다.
      - 데이터 파일: 거의 차 있다. 1434 는 9,928MB 중 9,896MB(빈 공간 약 32MB), 23302 는 7,880MB 중 7,867MB(빈 공간 약 13MB)를 쓴다. 최대 크기는 무제한이고 64MB 씩 늘어난다.
      - 그래서 import 데이터(약 353~380MB)는 데이터 파일이 자동으로 늘어야 들어간다. 두 DB 는 최대 크기가 무제한(로그는 2TB)이라, 될지 안 될지는 hmp 계정으로 볼 수 없는 디스크 빈 공간에 달려 있다. 두 DB 모두 이 경고가 나온다.
- **import 대상도 실행 담당자가 판단한다.** 어느 DB·스키마에 import 할지 정해 그 import 설정에만 `allowWrite: true` 를 적는다. 도구는 서버 확인(`expectServer`) · `allowWrite` · 대상 DB 이름 직접 입력으로 담당자가 정한 대상이 맞는지만 확인한다.
- **preExport — 되돌림을 넘는 안전장치**: rollback 은 「실패한 import」를 되돌린다. 「성공했지만 잘못 고른 export 를 import 한 경우」는 되돌리지 못한다. 그래서 import 직전 export 를 둘 수 있다. 둘지는 실행 담당자가 판단한다(결정 11). 설정에 `import.preExport` 가 있으면 BEGIN 전에 대상의 현재 스키마를 그 폴더에 export 해 둔다. 잘못 import 했으면 그 폴더로 다시 import 한다. preExport 가 실패하면 쓰지 않는다. 대상 스키마가 아직 없으면 건너뛰고 보고한다.

### 6-3. 검증 — 원본과 건수·정의를 맞춰 본다

export 는 「파일이 원본을 빠짐없이 담았나」(V1), import 는 「대상이 원본과 같아졌나」(V2)를 매번 확인한다. 기준값은 export 때 manifest 에 남긴다.

**manifest 에 남기는 기준값**

| 항목 | 내용 |
|---|---|
| 표별 건수 | `COUNT_BIG(*)` · 파일에 쓴 행 수 |
| 표별 체크섬 | export 한 칸만으로 계산한 `CHECKSUM_AGG(BINARY_CHECKSUM(…))` (`omit`·`hash` 칸은 빼고 — import 때 대상 값을 유지하는 칸이므로. 대상도 같은 칸 목록으로 계산한다) |
| 표별 처리 | `data` / `structure_only` / `exclude` / `omit`·`hash` 칸 목록 — import 가 무엇을 남길지, 검증에서 무엇을 뺄지 알기 위해 |
| 객체 유형별 개수 | 표 · 칸 · 뷰 · 스칼라/인라인/테이블 함수 · 프로시저 · 트리거 · 시퀀스 · 인덱스 · PK/UK · FK · CHECK · DEFAULT · 사용자 형식 |
| 객체별 해시 | 도구가 만든 객체 파일(`tables/<표>.sql` 등)의 SHA-256 |
| 파일별 해시 | export 폴더의 모든 파일의 SHA-256 — import ② 에서 손상·손으로 고친 파일을 찾는다 |
| 모듈별 정의 해시·줄 수 | 프로시저·함수·뷰·트리거의 `sys.sql_modules.definition` 을 정규화(줄바꿈 LF 통일 · 줄 끝 공백 제거 · 끝 빈 줄 제거)한 뒤 SHA-256 과 줄 수 |
| 모듈별 SET 옵션 | `sys.sql_modules` 의 `uses_ansi_nulls` · `uses_quoted_identifier` |
| V1 결과 | 통과 · 변동 · 실패 |

**모듈의 일치는 해시로 판정한다.** 줄 수는 보고서에서 차이의 크기를 보여 주는 참고값이다. 조건 하나만 바뀌면 줄 수가 같아도 해시는 달라진다. 다른 스키마 이름으로 import 했으면(예: `hmp20`) 정의 안의 스키마 이름을 import 와 같은 규칙으로 바꾼 뒤 해시를 비교한다.

**V1 — export 직후**

| 검사 | 방법 | 실패하면 |
|---|---|---|
| 표 건수 | 읽기 전 `COUNT_BIG` = 파일에 쓴 행 수 = 읽은 뒤 `COUNT_BIG` | 그 표만 다시 읽는다(2회까지). 그래도 다르면 export 중에 쓰기가 있었던 것이므로 manifest 에 「변동」으로 표시하고 경고한다 |
| 객체 수 | 카탈로그의 유형별 개수 = 만든 객체 파일 수 (규칙상 제외는 빼고) | **도구 결함 → 실패로 기록하고 멈춤** |
| 모듈 정의 | 파일에 쓴 모듈 본문의 해시 = `sys.sql_modules` 정의의 해시 | **실패로 기록하고 멈춤** |
| 민감 칸 | `omit`·자동 omit 칸 이름이 데이터 파일에 없음 · `hash` 칸에 원래 값이 없고 해시만 있음 | **실패로 기록하고 멈춤** |
| 미분류 표 (§5-2) | `types_file`·`patterns` 어디에도 없는 표 | 경고. 표 이름 · 행 수 · MB · 칸 목록 · 적용한 처리(구조+데이터 / 5만 초과로 구조만) · 자동 omit 한 칸을 보고서에 적는다 |
| 자동 omit 칸 (§5-2) | `auto_omit_patterns` 에 걸려 뺀 칸 | 경고. 표·칸 이름을 보고서에 적는다 |

V1 이 실패했거나 실행 중 오류(권한 부족 포함, §5-3)로 멈춘 export 는 manifest 에 「실패」로 남는다. 실행 담당자는 그 결과를 쓰지 않는다. import 는 그런 export 를 읽지 않는다(§4-2 ②).

**V2 — import 의 COMMIT 직전(트랜잭션 안) · `verify` 명령도 같은 검사**

대상 DB 를 다시 읽어 manifest 와 비교한다. 트랜잭션 안에서는 자기가 바꾼 내용을 그대로 읽을 수 있다. 불일치이면 ROLLBACK 한다(§6-2).

| 검사 | 기대값 |
|---|---|
| 객체 유형별 개수 | 원본과 같음. 남긴 대상 고유 객체는 「대상에만 있음」, `exclude` 표는 빼고 센다 |
| 객체별 해시 | 대상에서 같은 생성기로 만든 객체 파일 해시 = manifest 값 |
| 모듈 정의 해시·줄 수 | 해시가 같음. 다르면 원본/대상 줄 수와 다른 줄의 diff 를 보고서에 붙임 |
| 모듈 SET 옵션 | `uses_ansi_nulls` · `uses_quoted_identifier` 가 원본과 같음 (정의 해시만으로는 이 차이를 알 수 없음) |
| 표 건수·체크섬 (`data` 표) | 건수와 체크섬이 원본과 같음. `keepRows` 가 있는 표는 행 단위로 비교하고 `keepRows` 조건에 맞는 행은 빼고 본다 |
| `structure_only` 표 | 구조만 비교 (건수는 비교하지 않음) |
| `exclude` 표 | 비교하지 않음 (manifest 에 없음) |
| 시퀀스 현재값 | 대상 값 ≥ 원본 값 |

**보고서와 종료 코드**

- export 는 `<export 경로>/report/export_<yyyymmdd-hhmmss>.md`·`.json` 을, import·verify 는 실행한 현재 폴더의 `report\import_<대상 DB>_<yyyymmdd-hhmmss>.md`·`.json` 을 만든다(설정에 `reportPath` 를 두면 그곳). import 보고서는 export 폴더에 쓰지 않는다 — 대상 서버의 정보가 원본 export 에 섞이지 않게.
- 요약 표에는 객체 유형별로 원본·대상 개수와 결과를 적는다. 이어서 표 불일치 목록(원본 건수 · 대상 건수 · 차이 · 체크섬 · 사유)과 모듈 불일치 목록(원본 줄 · 대상 줄 · 해시)을 붙인다.
- 사유는 셋 중 하나로 적는다: **규칙상 차이**(`structure_only` · `exclude` · `keepRows` · 남긴 대상 고유 객체 · `hash` 칸 값) · **export 중 변동**(V1 표시) · **불일치**.
- 종료 코드: `0` 완전 일치 · `1` 규칙상 차이, 변동, 미분류 표·자동 omit 칸·「목록에만 있음」·호환성 수준 경고·용량 경고만 있음 · `2` 불일치 · 실행 중 오류(권한 부족 포함, §5-3) · 프로그램 예외 · 중단(import 는 ROLLBACK 됨, §6-2) 또는 실행 중 멈춤(§4-1·§4-2 의 빨간 칸). 이 값으로 성공 여부를 판단한다.

---

## 7. 안전장치

| 장치 | 내용 |
|---|---|
| 서버 확인 | 접속할 때마다 `@@SERVERNAME`·DB 이름이 설정의 `expectServer`·`database` 와 같은지 확인. 다르면 멈춤 (1433 은 1434 와 다른 DB 다 — 판 3 실측) |
| 원본 읽기 전용 | export 연결로는 SELECT 외 문장을 보내지 않음(실행 직전 검사). hmp 계정에는 쓰기 권한도 있기 때문. 특히 `192.168.1.170:1434` / `ERP` 는 읽기 전용이다 — import 설정을 만들지 않는다 (§8-2) |
| 쓰기 대상 제한 | import 대상은 실행 담당자가 판단해 그 설정에 `allowWrite: true` 를 적는다. 도구는 그 값이 있는 DB 에만 쓰고, 실행할 때 대상 DB 이름을 직접 입력해 확인한다 |
| 대상 확인 | SQL Server 2022(판 16)가 아니거나(export·import) 서버·DB 정렬이 원본과 다르면(import) 멈춤(지원하지 않음) · 호환성 수준 · 권한 검사 (§5-3) |
| 권한 부족 오류 | 권한 검사를 지나 실행 중에 권한 부족 오류가 나면 오류 번호·메시지·실패한 파일·문장·객체를 표시하고 종료. import 는 ROLLBACK 후 종료, export 는 manifest 에 실패 기록. 디스크 빈 공간 조회만 예외로 경고 (§5-3 · §6-2) |
| export 무결성 | import 는 V1 이 실패했거나 실행 중 오류(권한 부족 포함)로 멈춘 export 와, 파일 해시가 manifest 와 다른 export 를 읽지 않는다 |
| 용량 경고 | import 전에 import 파일 크기와 대상 DB 의 로그·데이터 파일 빈 공간·최대 크기를 비교해 모자라거나 디스크 여유를 확인하지 못하면 경고만 하고 계속한다. 확인은 실행 담당자 몫이다 (§6-2) |
| 실패하면 rollback | import 전체를 트랜잭션 하나로 실행. SQL 오류(공간 부족 포함)·프로그램 예외·검증 불일치·연결 끊김·중단(Ctrl+C)이면 import 전 그대로 (§6-2) |
| import 전 export | 실행 담당자가 판단해 `preExport` 를 두면 import 직전 대상 상태를 export 해 둔다. 잘못 고른 export 를 import 했을 때 되돌리는 용도 (§6-2) |
| 대상 데이터 보존 | 규칙상 export 하지 않은 대상 데이터·`keepRows`·exclude 표·대상 고유 객체는 남긴다 (§6-1) |
| 모듈 SET 옵션 보존 | 모듈마다 원본 SET 옵션으로 만든다. V2 가 비교한다 (§6-1 · §6-3) |
| 자격증명 | 비밀번호는 비밀 공급자에서만 읽는다(§5-1). 지금은 임시로 JSON·환경변수·입력. 로그·보고서·manifest 에 쓰지 않는다. 비밀 저장소가 정해지면 공급자를 바꾼다 |
| 민감 칸 | §3-3 규칙 · V1 민감 칸 검사 · 실행 담당자의 규칙 결정·경고 확인·넘기기 전 확인 (§3-3) |

---

## 8. 프로그램 구성

```text
hmpdb/
  cli.py           명령 해석 (export · import · verify) · 값 순서: 파라미터 → 설정 JSON
  config.py        설정 JSON 읽기·검사 (임시 구성 — 비밀 저장소가 정해지면 접속 정보 공급도 바꿀 수 있게 이 모듈에 모음)
  secrets.py       비밀 공급자: json · env · prompt (지금) → 1password · protonpass · vaultwarden (나중)
  conn.py          접속 · 서버 확인 · 읽기 전용 강제 · 트랜잭션
  catalog.py       카탈로그 → 객체 모델 · 의존 순서(sys.dm_sql_referenced_entities) (§5-3)
  rules.py         규칙 파일 → 표·칸 처리 판정 (§5-2)
  ddl.py           객체 모델 → 결정적 CREATE 문 (객체당 파일)
  data.py          결정적 데이터 export · 리터럴 · 해시 버킷
  exporter.py      export 흐름 ①~④ (§4-1)
  importer.py      import 흐름 ①~④ · 보관·DROP·실행·되돌림 · GO 분할 실행 (§4-2, §6)
  verify.py        manifest 기준값 생성 · V1 · V2 (§6-3)
  report.py        보고서 · 종료 코드
```

- 실행하는 PC 에 필요한 것: Python 3(작성 PC 는 3.14) · pymssql(작성 PC 는 2.4.2) · PyYAML(규칙 파일). 다룰 DB 에 네트워크로 닿아야 한다. 도구는 git 을 쓰지 않는다.
- 각 명령은 한 번 실행하고 끝난다.

### 8-1. 소스 위치와 실행 경로

**도구 소스** — 작업공간은 아래 폴더다(결정 8). erp·erp-h 저장소에는 두지 않는다.

```text
D:\root\docs\DEV\vsc_workspaces\hmp202061112-hmpcoms\hmp20261116A\works\2026\202612\20261209\dev\
  hmpdb\                      패키지 (§8 의 모듈)
  tests\                      시험 (§9-1)
  examples\
    export.example.json       설정 예시 (비밀번호 없음)
    import.example.json
    HMP.rules.yml             규칙 파일 예시 (§5-2)
  README.md                   설치 · 설정 · 명령 사용법
```

**실행 경로는 고정하지 않는다.** export·import 는 어느 PC 에서든 돌린다. 그래서 설정 파일 위치, export 경로, 규칙 파일 위치를 코드에 박지 않는다. 설정 파일은 `--config` 로, export 경로는 설정의 `path` 나 `--path` 로 준다.

- manifest 의 「도구 판」에는 도구 소스의 판(`hmpdb/__init__.py` 의 버전)을 적는다. 어느 PC 에서 export 했는지 알 수 있게 PC 이름도 함께 적는다.

### 8-2. 개발에 쓰는 DB

| DB | 개발 중 쓰임 | 규칙 |
|---|---|---|
| `192.168.1.21:23302` / `ERPH202611A` | import·verify 개발과 시험(§9-1)의 쓰기 대상 · export 시험 | **오류나 예외가 나면 rollback 한다.** 이 DB 에 쓰는 모든 일(import · 시험 스키마 준비 · 시험 데이터 변경)을 트랜잭션 안에서 하고, SQL 오류 · 프로그램 예외 · 검증 불일치 · 연결 끊김 · 중단 중 무엇이든 나면 ROLLBACK 해서 쓰기 전 상태로 둔다 |
| `192.168.1.170:1434` / `ERP` | export 개발과 시험의 원본 | **읽기 전용.** SELECT 만 보낸다. 이 DB 의 import 설정은 만들지 않고 `allowWrite` 를 주지 않는다. hmp 계정에 쓰기 권한이 있어도 쓰지 않는다 |

- 시험 코드는 1434 연결을 늘 export(읽기 전용) 모드로만 연다. 시험이 끝나면 그 연결로 SELECT 외 문장이 0건이었는지 확인한다(T6).
- 이 규칙은 운영에서도 그대로다. 1434 는 export 원본으로만 쓰고, import 대상은 실행 담당자가 1434 밖에서 고른다(결정 5).

---

## 9. 작업 단계와 일정(추정)

| 단계 | 할 일 | 추정 |
|---|---|---|
| 0 | 결정(§10) 반영 · 규칙 파일 초안 · 분류 문서 CSV 에서 `types_file` 생성 · 민감 칸 목록 확정 · `23302 / ERPH202611A` 에 시험용 빈 스키마(`HMP_T`·`hmp20` 은 hmp 소유, `HMP_D` 는 dbo 소유)를 확보(§9-1 · 결정 7) · 트랜잭션 안에서 못 쓰는 객체 유무 확인(전체 텍스트 인덱스는 두 DB 에 없음 — 실측) | 0.5일 |
| 1 | 설정 JSON · 비밀 공급자(json·env·prompt) · 접속·서버 확인(판 16)·카탈로그 · 의존 순서 (`config`·`secrets`·`conn`·`catalog`) | 1.5일 |
| 2 | 결정적 DDL export · 모듈 SET 옵션 (`ddl`) | 1.5일 |
| 3 | 결정적 데이터 export · 버킷 · 민감 칸 처리 (`data`·`rules`) | 1.5일 |
| 4 | export 흐름 · V1 · 보고서(권한 부족 오류 표시 포함) (`exporter`·`verify`·`report`) | 1일 |
| 5 | import: 경로 확인 · 대상·권한 검사 · 권한 부족 오류 표시 후 종료 · 용량 경고(import 파일 크기 · 대상 파일 빈 공간) · 보관 · DROP · 실행 · 트랜잭션·rollback · preExport (`importer`) | 3일 |
| 6 | V2(SET 옵션 포함) · 종료 코드 · `verify` 명령 | 1일 |
| 7 | 시험 (§9-1) | 2.5일 |
| 8 | 사용 설명서(설치 · 설정 파일 · 명령 사용법) | 0.5일 |
| | **합계** | **약 13일** |

### 9-1. 시험

| # | 시험 | 통과 기준 |
|---|---|---|
| T2 | 왕복: export → 빈 시험 스키마에 import → 그 스키마를 다시 export | 스키마 이름만 빼고 처음 export 와 바이트 단위로 같음 |
| T3 | 최소 diff: 시험 스키마에서 행 1개 수정·추가, 칸 1개 추가 후 다시 export | 앞 export 와의 차이가 그 줄들만 |
| T4 | rollback — 실행 중 오류: 시험용 export 의 중간 파일에 잘못된 문장을 넣고(해시 검사는 시험 옵션으로 끔) import | 종료 코드 2 · 대상 스키마가 import 전과 같음(import 전·후 export 가 바이트 단위로 같음) |
| T5 | rollback — 검증 불일치·연결 끊김: ① V2 불일치를 일으키는 시험 ② import 도중 연결을 끊음 | ① 종료 코드 2 · 대상 그대로 ② 대상 그대로 · 다음 실행에서 「끝나지 않은 import」 안내 |
| T6 | 안전장치: 1433 을 1434 로 적은 설정, `allowWrite` 없는 대상에 import, 원본 연결로 UPDATE · 시험 전체에서 1434 / ERP 연결로 보낸 문장 확인 | 모두 거부 · 1434 / ERP 에 SELECT 외 문장 0건 |
| T7 | 민감 칸 | `omit` 칸 값이 export 폴더 어디에도 없음 (폴더 전체 grep) |
| T8 | 리터럴 | NULL·`'`·줄바꿈·한글·이모지·datetime2(7)·float·varbinary 왕복 일치 |
| T9 | 성능 | 1434 export 전체 시간 · import 전체 시간 · import 때 트랜잭션 로그 최대 사용량 · 데이터 파일·tempdb 증가량 · export 폴더 크기 기록 → §6-2 의 import 파일 크기와 실제 증가량의 차이 확인 |
| T10 | 검증이 잡아내는가: 시험 스키마에서 ① 행 1개 삭제 ② 프로시저 본문의 조건 1개 변경(줄 수 같음) ③ 함수 1개 삭제 ④ `keepRows` 대상 행 변경 ⑤ export 중 다른 연결로 행 추가 — `verify` 로 확인 | ①②③ 은 종료 코드 2 와 해당 항목 표시(②는 줄 수 같고 해시 다름으로 표시) · ④ 는 「규칙상 차이」로 종료 코드 1 · ⑤ 는 재읽기 후 일치하거나 「변동」 표시 |
| T11 | 미분류 처리(§5-2): 시험 스키마에 ① `password` 칸이 있는 작은 새 표 ② 6만 행 새 표 ③ 기존 분류 표에 `api_key` 칸 추가 | ① 구조+데이터, `password` 값 없음 ② 구조만 ③ 그 칸만 빠짐 · 셋 다 경고와 종료 코드 1 |
| T12 | 다른 DB · 다른 스키마 이름(§5-3): ① 다른 PC 의 SQL Server 2022 에 설정만 만들어 export ② `--target-schema hmp20` 으로 미리 만든 빈 스키마에 import ③ 판이 2022 가 아니거나 정렬이 원본과 다른 대상, 권한이 모자란 대상(dbo 소유 `HMP_D`)에 import | ① 정체 확인 통과 · `expectServer` 를 틀리면 멈춤 ② V2 종료 코드 0, 칸 정렬이 원본과 같음, 모듈 안 스키마 이름이 `hmp20`, `SESSION_CONTEXT` 키 문자열은 `hmp.` 그대로 ③ 쓰기 전에 무엇이 안 맞는지(지원하지 않는 판·정렬, 없는 권한) 알리고 멈춤 |
| T13 | 대상 데이터 보존(§6-1): omit 칸·`structure_only` 표·`keepRows` 행·exclude 표가 있는 대상에 import | 모두 import 전 값 그대로 · 종료 코드 1(규칙상 차이) |
| T14 | SET 옵션 보존(§6-1): 23302 의 HMP 를 export(`QUOTED_IDENTIFIER OFF` 모듈 3개)해 시험 스키마 `HMP_T` 에 import | V2 에서 모듈 SET 옵션이 원본과 같음 |
| T15 | 의존 순서(§5-3): hmp 계정으로 export | manifest 의 의존 순서가 비어 있지 않음 · `v_code` 가 `fn_code` 뒤에 만들어짐(실측: `v_code` 는 `fn_code` 를 부름) |
| T16 | 용량 경고·공간 부족(§6-2): ① 1434 의 HMP export 를 23302 의 `HMP_T` 에 import(데이터 파일 빈 공간 약 13MB < import 파일 크기) ② 시험 옵션으로 import 중간 문장이 오류 1105(파일 그룹 공간 부족)를 내게 함 | ① import 전에 import 파일 크기·대상 파일 빈 공간·최대 크기·디스크 여유 미확인을 적은 경고가 나오고 멈추지 않고 계속함 · 경고만 있으면 종료 코드 1 ② ROLLBACK · 종료 코드 2 · 대상 스키마가 import 전과 같음 |
| T17 | 권한 부족 오류(§5-3): ① 시험 옵션으로 사전 권한 검사를 끄고, DB 관리자가 dbo 소유로 만든 빈 시험 스키마 `HMP_D` 에 import ② 시험 옵션으로 export 중간에 서버 상태 보기 권한이 필요한 조회(`sys.dm_os_volume_stats`)를 넣음 | ① 「권한 부족」과 오류 번호(예: 2760)·메시지·실패한 파일·문장·객체가 화면과 보고서에 표시됨 · ROLLBACK · 종료 코드 2 · `HMP_D` 가 import 전과 같음 ② 「권한 부족」과 오류 297(또는 300)·메시지·실패한 문장이 화면과 보고서에 표시되고 종료 코드 2 · manifest 에 실패 기록 · 그 export 를 import 하면 거부됨 |

시험의 쓰기 대상은 `192.168.1.21:23302` / `ERPH202611A` 다(예: 시험용 스키마 `HMP_T`). 시험의 모든 쓰기(시험 스키마 준비 · 시험 데이터 변경 · import)는 트랜잭션 안에서 하고, 오류나 예외가 나면 rollback 한다. `192.168.1.170:1434` / `ERP` 는 export 원본으로만 읽는다(§8-2).

**시험용 스키마** — hmp 계정에는 CREATE SCHEMA 권한이 없다(2026-12-09 실측, §5-3). 그래서 시험용 스키마(`HMP_T`·`hmp20`)는 DB 관리자가 `CREATE SCHEMA HMP_T AUTHORIZATION hmp` 처럼 **hmp 소유로** 미리 만든다. dbo 소유로 만들면 hmp 에게 스키마 ALTER 가 없어 §5-3 권한 검사에서 멈춘다. 권한 부족 시험(T12 ③ · T17)에는 이 점을 이용해 **dbo 소유** 빈 스키마 `HMP_D` 를 하나 더 만들어 둔다. 「대상 스키마가 없으면 새로 만든다」 경로(`00_schema.sql`)는 CREATE SCHEMA 권한이 있는 계정으로만 시험할 수 있다.

---

## 10. 결정할 것 (사용자)

| # | 질문 | 제안 |
|---|---|---|
| 1 | **민감 데이터를 export 에 어떻게 둘까** (§3-3) | **담당 결정됨(2026-12-09)**: 실행 담당자가 민감 데이터도 담당하며, 규칙 파일로 처리를 정한다. 제안 기본값: 비밀값·인증 정보 칸은 `omit`. 개인정보 표(`partner`·`partner_bank_account`·`partner_rrno_archive`·`business_place` 등)는 데이터를 넣되 export 폴더 접근자를 제한. 또는 `structure_only` |
| 2 | 로그·시험 데이터(7GB)와 재해 대비 | **로그 결정됨(2026-12-09)**: export 는 구조만. 로그 데이터가 필요하면 DB 도구로 옮긴다(§1-2). 남은 것은 재해 대비로 .bak 을 별도 주기로 둘지다 |
| 3 | (삭제) | — |
| 4 | export·import 경로 | **결정됨(2026-12-09)**: 고정하지 않는다(§5-1 `path`). export 결과의 보관(git 등)은 도구 영역이 아니다 |
| 5 | 어느 DB 에 import 를 허용할까 (`allowWrite`) | **결정됨(2026-12-09)**: import 대상은 실행 담당자가 판단한다(§6-2). 단 `192.168.1.170:1434` / `ERP` 는 읽기 전용이라 import 대상이 아니다(§8-2) |
| 6 | (삭제) | — |
| 7 | 시험 장소 | **결정됨(2026-12-09)**: 개발·시험은 `192.168.1.21:23302` / `ERPH202611A`. 오류나 예외가 나면 rollback (§8-2). hmp 계정에 CREATE SCHEMA 가 없어(실측) 시험용 스키마 `HMP_T`·`hmp20` 은 DB 관리자가 hmp 소유로, 권한 부족 시험용 `HMP_D` 는 dbo 소유로 만들어 준다(§9-1). 남은 것은 만들어 줄 사람과, `00_schema.sql` 경로를 시험할 CREATE SCHEMA 권한 계정을 둘지다 |
| 8 | 도구 소스 위치 | **결정됨(2026-12-09)**: `…\works\2026\202612\20261209\dev` (§8-1) |
| 9 | 새로 생긴 미분류 표의 기본 처리 (§5-2) | **결정됨(2026-12-09)**: 구조+데이터, 단 5만 행 초과는 구조만. 민감 이름 칸은 자동 omit. 경고를 보고 실행 담당자가 `types_file` 에 등록 |
| 10 | 비밀 저장소 (§5-1) | **방향 결정됨(2026-12-09)**: 지금은 JSON 설정 파일이 임시 구성. 1Password · Proton Pass · Vaultwarden 등이 정해지면 비밀 공급자를 바꾼다. 남은 것은 어느 것으로 할지 |
| 11 | import 설정에 import 직전 export 폴더(`preExport`)를 둘까 (§6-2) | **결정됨(2026-12-09)**: 실행 담당자가 판단한다. 참고: rollback 은 실패만 되돌리므로, 잘못 고른 export 를 import 한 경우의 되돌림용이다 |
| 12 | 지원할 SQL Server 판·정렬 (§5-3) | **결정됨(2026-12-09)**: SQL Server 2022(버전 16)만 대상으로 한다. 판·정렬이 다른 대상은 지금은 고려하지 않으며, 그런 대상은 export·import ① 에서 멈춘다 |

---

## 11. 위험과 대응

| 위험 | 영향 | 대응 |
|---|---|---|
| 설정 JSON 의 비밀번호 유출 (임시 구성) | DB 계정 노출 | 설정 파일을 export 폴더 밖에 둠 · `env` 공급자 권장 · 파일 권한을 그 사용자만 · 비밀 저장소로 교체(결정 10) |
| 트랜잭션이 커서 로그·데이터 파일이 모자람 | import 실패 · 로그·데이터 파일이 늘어 디스크를 채움(ROLLBACK 해도 늘어난 파일은 남음) | import 전 import 파일 크기와 대상 DB 용량(로그·데이터 파일 빈 공간 · 최대 크기)을 비교해 경고만 함(tempdb 파일 크기·최대 크기는 경고에 함께 적음) · 확인하지 않고 실패한 것은 실행 담당자 책임(§0) · 공간 부족으로 실패하면 ROLLBACK (§6-2) · 최대 사용량 실측(T9) · T16 |
| 지원하지 않는 판·정렬의 대상 | 실행 중 실패 · 정렬 충돌 · 값이 깨짐 | export·import ① 에서 SQL Server 2022(판 16)인지, import ① 에서 원본과 같은 정렬인지 확인하고 아니면 멈춤 (§5-3 · 결정 12) · T12 ③ |
| 도구 계정의 권한이 모자람 | 스키마를 만들지 못함 · 실행 중 권한 오류로 실패 · 의존 관계가 조용히 0행이라 모듈을 잘못된 순서로 만듦 · 디스크 여유를 못 봄 | 권한 검사를 스키마 있음/없음으로 나눠 없는 권한을 알리고 멈춤 · **실행 중 권한 부족 오류가 나면 오류내용(번호·메시지·파일·문장·객체)을 표시하고 종료**(import 는 ROLLBACK · 종료 코드 2) · 의존 관계는 `sys.dm_sql_referenced_entities` 로 읽음 · 디스크 여유를 못 보면 용량 경고에 적음(예외) (§5-3 · §6-2) · 시험 스키마 `HMP_T`·`hmp20` 은 hmp 소유로, 권한 부족 시험용 `HMP_D` 는 dbo 소유로 미리 만듦(§9-1) · T12 ③ · T15 · T17 |
| 다시 만든 모듈의 SET 옵션이 바뀜 | 모듈 동작이 바뀜 | 모듈 SET 옵션 보존 · V2 에서 SET 옵션 비교 (§6-1 · §6-3) · T14 |
| 스키마 이름 바꾸기가 문자열까지 바꾸거나 일부를 놓침 | 모듈이 오류 없이 틀린 값을 돌려주거나 원본 스키마를 가리킴 · V2 도 같은 규칙으로 바꿔 보므로 못 잡음 | 리터럴·주석 밖 식별자만 대소문자 구분으로 바꿈 · 바꾼 뒤 원본 스키마 이름이 남으면 멈춤 (§5-3) · T12 ② |
| 원본 계정의 쓰기 권한 | 도구 결함으로 원본 변경 | export 연결 SELECT 강제 · 1434 / ERP 는 읽기 전용, import 설정 없음(§8-2) · T6 |
