# MSSQL 스키마 스크립트 백업·형상관리·동기화 도구 — 계획서 (판 5)

- 작성일: 2026-12-09
- 판 이력
  - 판 1: 스키마 export/import 도구.
  - 판 2·3: 개발자 서버 동기화 중심. 앱 동작(메뉴·설정 보존, feature-db-sync)과 엮어 설계.
  - **판 4**: 사용자 정정 — 「이 도구는 erp·erp-h 와 직접 관계없는 **DB 백업·복구 관리 도구**다. 지정 스키마의 객체와 데이터를 스크립트로 export 해 **git 저장소에 push** 해서 백업과 형상관리를 한다. .bak 대신 스크립트를 쓰는 이유는 변경이 일부일 때 동기화 부담을 줄이고, 스키마 전체를 일괄 동기화할 수 있기 때문이다.」 이에 맞춰 앱 관련 내용을 빼고 다시 씀. 판 3 의 실측은 §1 과 시험 기준으로 남김.
  - 판 4 보완(같은 날): §1-1 행 수 재측정(인덱스 중복 합산 정정) · 테이블 데이터 유형 분류 연결 · **§6-3 검증**(export 직후·import 뒤 건수·체크섬·객체 수·모듈 정의 해시·줄 수 비교) 추가 · §5 표 처리 판정 순서(유형 목록 → 패턴 → 미분류: 구조+데이터, 5만 행 초과는 구조만, 민감 칸 자동 omit) 추가(결정 9) · §8-1 소스 위치(`20261209\dev`)와 PC 별 실행 경로 설정 추가 — export·import 경로와 git 저장소는 고정하지 않음(결정 4·8) · §5-1 DB 등록: 1434·23302 밖의 어떤 SQL Server DB 든 등록해 export·import·동기화(`db add`·`db check` · PC 별 접속 주소 · 호환성 검사 · 다른 이름 스키마 복원) · 실행 주기·시각 고정 안 함(결정 6 · 도구에 스케줄 없음 · 동시 backup 충돌 방지) · **§4-1·§4-2 export·import 흐름도** 추가, 흐름도를 그리며 드러난 본문 모순 정리 — `restore --full` 이 export 하지 않은 대상 데이터(구조만 표·omit·hash 칸·keep_rows·exclude 표)를 보관 후 되돌림(§6-2) · CHANGES.md 는 commit 때 생성 · backup 시작 때 원격 받아 fast-forward · export 때 낡은 파일 삭제 · `apply` 도 접속부터 다시 · plan 뒤 바뀌어 건너뛴 표는 종료 코드 1 · `--target-schema` 도 등록 필요 · backup 은 다시 만들 별칭/스키마 폴더의 미커밋 변경만 되돌리고 그 폴더만 commit · push 못 한 commit 은 다음 backup 때 함께 push · 증분의 `omit`·`hash` 칸은 쓰지 않고 체크섬에서도 뺌 · 승인 안 한 항목은 「규칙상 차이」 · `apply` 뒤 되돌리기 스크립트는 실제 적용한 단위만 · `apply` 는 sync 스크립트 머리의 commit 으로 manifest 를 읽음 · 태그에 스키마 포함 · 갈라짐은 `backup --drop-unpushed` · 도구 표 `_hmpdb_*` 는 늘 export 제외 · 승인 파일 `approve_<스크립트>.yml`(plan 이 틀 생성) · restore 는 남기는 객체의 FK·SCHEMABINDING 을 떼었다 다시 붙임 · restore 의 별칭 입력이 통째 교체의 승인 · `commit` 단독 실행은 V1 결과·원격을 확인 · 쓰기 전 backup 뒤 대상 규칙 다시 읽기 · 되돌리기 스크립트가 바꾼·지운 객체·칸도 되돌림 · restore 가 다시 만드는 표의 대상 고유 칸·딸린 객체도 `drop_objects` 규칙을 따름 · V2 는 `exclude` 표를 세지 않음 · sync 스크립트 머리에 판정용 대상 규칙을 남겨 apply 때 항목별 비교 · 증분도 `structure_only` 행·`exclude` 표를 건드리지 않음 · 칸 규칙 순서 omit → hash → allow → 자동 omit.
  - **판 5**(같은 날): 사용자 정정 — 「export 는 항상 전체 스키마와 객체다. export 는 DBMS 접속 정보 확인 · export 경로 확인 · export 결과 확인. export 결과 push 는 git-scm 등에서 진행. import 일부 또는 전체의 선택은 사용자가 git diff 등으로 판단한다. 일부는 DB 도구로 진행한다. 그러므로 import 대상은 전체이다. import 는 DBMS 접속 정보 확인 · import 경로 확인 · import 결과 확인. hmp 는 hmp20, hmp55, hmpty 등이 될 수 있다.」 → §4 명령을 `export`·`import`(전체)·`verify`·`cred`·`db` 로 줄이고 두 흐름도를 「접속 정보 확인 → 경로 확인 → 실행 → 결과 확인」 으로 다시 그림. 도구 안의 git commit·push·태그·원격 맞추기, 증분 `plan`·`apply`·승인 파일·되돌리기 스크립트는 **판 5 에서 뺌**(판 4 보완의 해당 항목은 이력으로만 남김).

## 0. 한 줄 요약

지정한 DB·스키마의 **객체 DDL 과 데이터를 결정적(항상 같은 입력 → 같은 출력) SQL 스크립트로, 항상 스키마 전체를 export** 한다. 사람이 그 결과를 git 도구로 commit·push 해서 시점별 백업과 변경 이력을 남긴다. import 는 export 경로의 스크립트로 어떤 DB 의 스키마든 **통째로**(전체) 맞춘다. 일부만 반영할지는 사용자가 git diff 등으로 판단하고, 일부 반영은 DB 도구로 한다.

| 구분 | 내용 |
|---|---|
| 대상 DB | **등록한 SQL Server DB 는 무엇이든** — 다른 PC·서버의 DB 를 등록하면(§5-1) 같은 방식으로 export·import·동기화한다. 처음 등록할 것: `192.168.1.170:1434` / `ERP` (서버 이름 `sql-h`) · `192.168.1.21:23302` / `ERPH202611A` (서버 이름 `VPC033\MSSQL2022DEV`) |
| 대상 스키마 | 고정하지 않음 — `HMP`·`hmp20`·`hmp55`·`hmpty` 등 (export 는 `--schema`, import 는 `--target-schema` · 다른 이름의 스키마로 import 가능) |
| 하지 않는 것 | 앱(erp·erp-h) 설정·캐시·메뉴 같은 업무 판단. 그런 판단이 필요하면 사용자가 규칙 파일(§5)로 지정한다 |

---

## 1. 왜 스크립트 + git 인가 — .bak 과 비교

| 항목 | .bak (DB 백업) | 스크립트 + git (이 도구) |
|---|---|---|
| 단위 | DB 전체 | **스키마 하나** (객체·테이블 단위로 고를 수 있음) |
| 일부만 바뀐 경우 | 매번 전체 백업·전체 복원 | 바뀐 객체·행만 diff → **증분 적용** |
| 변경 이력 보기 | 안 됨 (파일 단위) | `git log`·`git diff` 로 객체·행 단위 확인 |
| 다른 서버로 옮기기 | 같은 판 이상 SQL Server 에 DB 통째 복원 | 스키마만 다른 DB 에 생성·동기화 |
| 복원 속도·정확성 | 빠르고 완전 | 느림(스크립트 실행). 도구가 정확히 만들어야 함 |
| 큰 로그 테이블 | 문제없음 | git 에 넣기 부적합 (§1-2) |
| 시점 일관성 | 백업 시점 일관 | 스냅샷 격리가 꺼져 있으면 테이블 사이 시점이 어긋날 수 있음 (§1-3) |

**판단**: 이 도구는 「스키마 형상관리 + 부분 동기화」에 맞다. **.bak 을 완전히 대체하지는 못한다**(큰 로그 데이터, 시점 일관성). 그래서 로그성 데이터와 재해 대비는 .bak 을 함께 두는 것을 제안한다(§10 결정 2).

### 1-1. 실측 — 두 DB 규모 (2026-12-09, hmp 계정 읽기 전용 조회)

묶음은 테이블별 데이터 유형 분류([HMP_테이블_데이터유형_분류.md](HMP_테이블_데이터유형_분류.md))의 백업 권장을 따른다. 행 수는 힙·클러스터 인덱스 기준(`COUNT_BIG(*)` 와 일치 확인), MB 는 인덱스 포함 사용량이다.

| 묶음 | 1434 / ERP | 23302 / ERPH202611A | git 에 담는 기본값 |
|---|---|---|---|
| 기준·설정·정의·조직·업무·지식·개발·시험 정의 | 609개 · 94만 행 · **380MB** | 570개 · 86만 행 · 353MB | 구조 + 데이터 |
| 로그·감사·통계 · 실행 상태 · 시험 결과 | 164개 · 211만 행 · **7.3GB** | 151개 · 188만 행 · 4.3GB | **구조만** |
| 백업·레거시 사본 (`_bak_*` `bak_*` `zz_bak_*` `*_bak_*` `_legacy_*`) | 178개 · 116만 행 · 174MB | 173개 · 114만 행 · 171MB | **제외** |
| 데이터 포함 테이블 중 큰 것 | `label` 41만 행 · `partner`·`partner_ext` 각 7.9만 행 · `message` 6만 · `exchange_rate` 5.2만 | `label` 35만 행 · `message` 5만 · 나머지 같음 | 버킷 나누기 (§3-2) |
| 함수·뷰·프로시저 · 시퀀스 | 57 · 402 | 49 · 387 | 구조 |
| PK 없는 테이블 | 181 (데이터가 있는 일반 테이블 중 1개) | 177 (같음) | §3-2 |

데이터 포함 380MB 는 SQL 텍스트로 바꾸면 수백 MB 가 되지만, git 은 압축 저장하므로 저장소는 그보다 훨씬 작을 것으로 본다(추정 · 0단계 실측). 이후 commit 은 바뀐 줄만 쌓인다.

### 1-2. 로그성 데이터를 git 에 넣지 않는 이유

- 7GB 의 대부분이 계속 쌓이는 행이다. 매일 commit 하면 저장소가 계속 커지고, 한 번 들어간 내용은 git 이력에서 지우기 어렵다.
- 복원할 때도 로그는 보통 필요 없거나, 대상 서버 고유 기록이라 덮으면 안 된다.
- 필요하면 규칙 파일에서 테이블별로 「데이터 포함」을 켤 수 있다.

### 1-3. 시점 일관성

- 두 DB 모두 `ALLOW_SNAPSHOT_ISOLATION` 과 `READ_COMMITTED_SNAPSHOT` 이 꺼져 있다. 복구 모델은 SIMPLE 이다.
- 그래서 export 중에 앱이 쓰면 테이블 A 와 B 의 시점이 조금 다를 수 있다.
- 대응은 둘 중 하나다. 그 DB 에 쓰기가 적은 시간에 export 하거나, DB 관리자가 `ALLOW_SNAPSHOT_ISOLATION ON` 을 켜서 export 전체를 스냅샷 트랜잭션 하나로 읽는다. hmp 계정은 db_owner 가 아니라서 이 설정을 직접 바꿀 수 없다(§10 결정 3).

---

## 2. 저장소 구성

```text
<백업 저장소>/                           (git 저장소 · 로컬 위치와 원격은 고정하지 않음 — §8-1 · 예: Gitea 비공개 hmplus/db-schema-backup)
  README.md
  rules/                                  규칙 파일 (§5) · 등록한 DB 마다 하나 (§5-1 `db add` 가 만듦)
    sqlh-1434-ERP.HMP.yml
    devsrv-23302-ERPH202611A.HMP.yml
    <별칭>.<스키마>.yml                   그 밖에 등록한 DB
    HMP.table_types.csv                   표 → 유형 목록 (같은 스키마의 모든 DB 가 함께 씀)
  sqlh-1434-ERP/HMP/                      DB 별칭 / 스키마
    manifest.json                         원본 서버 이름·판·정렬·호환성 수준, export 시각, export 한 PC, 규칙 판, 도구 판, 검증 기준값(§6-3: 표별 건수·체크섬, 객체 유형별 개수, 객체별 해시, 모듈 줄 수)
    schema/
      00_schema.sql                       CREATE SCHEMA
      types/  sequences/  tables/<표>.sql  (칸·DEFAULT·CHECK·PK·UK·인덱스)
      foreign_keys/<표>.sql  views/  functions/  procedures/  triggers/
      extended_properties.sql
    state/
      sequences_current.sql               시퀀스 현재값 (자주 바뀌므로 DDL 과 분리)
    data/
      <표>.sql                            작은 표: 한 파일
      <표>/00.sql … 0f.sql                큰 표: PK 해시 버킷 16개 (§3-2)
    CHANGES.md                            이번 commit 의 변경 요약 (도구가 생성)
  devsrv-23302-ERPH202611A/HMP/           같은 구조
  <별칭>/<스키마>/                         등록한 DB 마다 같은 구조
```

- 등록한 DB 마다 폴더를 나눠 한 저장소에 둔다. 어느 두 DB 든 같은 저장소 안에서 폴더끼리 비교할 수 있다.
- export 할 때마다 commit 하나를 만들고, 태그 `backup/<별칭>/<스키마>/<yyyymmdd-hhmmss>` 을 붙인다. 같은 이름의 태그가 이미 있으면 덮지 않고 멈춘다. 복원·동기화는 태그나 commit 을 지정해서 한다.
- 저장소는 어디에 있어도 된다. 로컬 클론 경로와 원격 주소는 실행하는 PC 마다 정한다(§8-1). 규칙 파일(`rules/`)이 저장소 안에 있으므로, 어느 PC 에서 클론하든 같은 규칙으로 export·import 한다.
- **백업 사본은 두 곳에 둔다.** 원격과 로컬 클론이 각각 사본이다. 원격을 git.hmplus.io 로 두면, 그 서버가 1434 와 같은 기계(192.168.1.170)이므로 원격만으로는 재해에 대비할 수 없다. 이때는 로컬 클론이 두 번째 사본이 되고, 필요하면 다른 원격을 하나 더 둔다(§10 결정 4).

---

## 3. export 형식 — git diff 가 작게 나오도록

### 3-1. 원칙

| 원칙 | 방법 | 이유 |
|---|---|---|
| 결정적 출력 | 객체·칸·제약은 이름순으로, 행은 PK 순으로. 공백·대소문자·리터럴 형식 고정. 생성 시각은 manifest 에만 기록 | 바뀌지 않은 객체·행은 diff 가 0 이어야 한다 |
| 객체 하나 = 파일 하나 | `tables/label.sql` 등 | 객체 단위로 이력을 보고 되돌릴 수 있다 |
| 행 하나 = 줄 하나 | `INSERT INTO [HMP].[label] ([system_id],…) VALUES (N'ERP',…);` | 한 행이 바뀌면 diff 도 한 줄. 파일 자체가 그대로 실행 가능한 SQL 이다(SSMS 에서도 실행) |
| 자동 생성 이름 정규화 | `DF__label__use_y__3A4B…` 같은 시스템 생성 제약 이름은 export 에서 **이름 없는 형태**로 쓴다 | 같은 정의인데 서버마다 이름이 달라 diff 가 나는 것을 막는다 |
| 자주 바뀌는 값 분리 | 시퀀스 현재값은 `state/` 로 분리 | 구조 diff 에 섞이지 않게 |
| 칸 정렬 명시 | 문자 칸 DDL 에 `COLLATE` 를 항상 적는다 | 기본 정렬이 다른 DB 로 복원해도 칸 정렬이 원본과 같게 만들어진다(§5-1) |

### 3-2. 데이터 파일

- **PK 해시 버킷**: 행이 많은 표(기본 5만 행 초과, 설정값)는 PK 값의 해시로 16개 파일에 나눈다. 행 수로 나누면 한 행이 추가될 때 뒤쪽 파일 경계가 전부 밀린다. 해시로 나누면 새 행은 자기 버킷 파일 하나만 바꾼다. 파일 하나가 수십 MB 이하로 유지된다(`label` 41만 행 ≈ 버킷당 2.6만 행).
- **PK 없는 표**: 모든 칸 순서로 정렬해 쓴다. 증분 동기화에서는 행을 짝지을 수 없으므로 그 표는 「통째 교체」로 처리한다. 일반 테이블 중 데이터가 있는 것은 1개뿐이다.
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

### 3-3. 민감 데이터 — 결정 필요 (§10 결정 1)

1434 기준 민감 칸이 있는 테이블은 백업 사본을 빼고 57개다(칸 이름 기준, 오탐 제거 후 · 전체 목록은 [HMP_테이블_데이터유형_분류.md](HMP_테이블_데이터유형_분류.md) §5). **git 에 한 번 push 하면 이력에서 지우기 어렵다.** 실제 위험한 예는 아래와 같다.

| 종류 | 예 |
|---|---|
| 비밀값 | `datasource.db_password` · `auth_policy.jwt_secret_key` · `ai_llm_provider.api_key_encrypted` · `bi_datasource.password_enc` · `attendance_sync_config.credential_json` · `ci_deploy_target.credential_key` |
| 인증 정보 | `ACT_ID_USER.PWD_` · `*.password_hash` · `doc_share_link.share_token` · `collab_guest_session.session_token` |
| 개인정보 | `business_place.representative_rrno_enc`(주민번호 암호문) · `partner`(7.9만 행) · `partner_bank_account`(2만 행) · `partner_rrno_archive` · 이메일·전화 칸 |

규칙 파일로 고를 수 있게 한다.

| 처리 | 결과 | 복원 때 |
|---|---|---|
| `omit` 칸 빼기 | 그 칸을 export 하지 않음 | 대상의 현재 값 유지 (새 행이면 NULL 또는 DEFAULT) |
| `hash` 해시로 바꾸기 | 같은지만 비교할 수 있음 | 복원 불가 → 대상 값 유지 |
| `data: none` 표 데이터 빼기 | 구조만 | 대상 데이터 유지 |
| 그대로 | 완전 백업 | 완전 복원. 저장소 접근 권한이 곧 데이터 접근 권한이 된다 |

제안 기본값: **비밀값·인증 정보 칸은 `omit`**, 개인정보 표는 결정에 따른다. 저장소는 Gitea **비공개**로 만들고 접근자를 제한한다.

---

## 4. 명령 (판 5)

| 명령 | 하는 일 | DB 에 쓰나 |
|---|---|---|
| `export <DB> [--schema <스키마>] [--out <export 경로>]` | 스키마 **전체**(모든 객체 + 규칙에 따른 데이터)를 export 경로에 스크립트로 쓴다. 항상 전체다 | 아니오 |
| `import <export 경로> <DB> [--target-schema <스키마>]` | export 경로의 스크립트로 대상 스키마를 **전체** 재구성한다 | **예** |
| `verify <export 경로> <DB> [--target-schema <스키마>]` | import 결과 확인(§6-3 V2)만 따로 실행 | 아니오 |
| `cred set <DB>` | 그 PC·그 Windows 사용자의 DB 자격증명 등록 (§7) | 아니오 |
| `db add <DB> --host --port --database [--schema]` · `db check <DB>` · `db list` | DB 접속 정보 등록·확인·목록 (§5-1) | 아니오 |

- `<DB>` 는 등록한 DB 별칭이다(§5-1). 접속 정보는 등록 정보와 그 PC 의 설정(§8-1)에서 읽는다.
- **스키마 이름은 고정하지 않는다.** `HMP` 외에 `hmp20`·`hmp55`·`hmpty` 등이 될 수 있다. export 는 `--schema`, import 는 `--target-schema` 로 준다. 원본과 다른 이름으로 import 하면 정의 안의 스키마 이름을 같은 규칙으로 바꾼다(§5-1).
- **도구가 하지 않는 것**
  - git commit·push: export 결과를 git-scm 등 git 도구로 사람이 commit·push 한다.
  - 일부(증분) import: 일부만 반영할지 전체를 반영할지는 사용자가 git diff 등으로 판단한다. 일부 반영은 DB 도구로 한다. 이 도구의 import 는 항상 전체다.

예: 1434 의 HMP 를 export 하고, 23302 의 `hmp20` 스키마로 import

```text
hmpdb export sqlh-1434-ERP --schema HMP --out D:\backup\hmp-schema\sqlh-1434-ERP\HMP
(git 도구로 diff 확인 → commit·push)
hmpdb import D:\backup\hmp-schema\sqlh-1434-ERP\HMP devsrv-23302-ERPH202611A --target-schema hmp20
```

### 4-1. export 흐름

① DBMS 접속 정보 확인 → ② export 경로 확인 → ③ export → ④ export 결과 확인.
- 빨간 칸은 멈추는 곳으로, 종료 코드는 2 다.
- 노란 칸은 경고를 남기고 계속하는 곳으로, 경고가 있으면 종료 코드는 1 이다(§6-3).

```mermaid
flowchart TD
    S(["hmpdb export DB [--schema 스키마] [--out export 경로]"]) --> C1

    subgraph SC1["① DBMS 접속 정보 확인"]
        C1["등록 정보 읽기: rules/DB.스키마.yml<br/>주소는 PC 설정 dbs: 가 있으면 그것"] --> C2["자격증명 읽기: 이 PC 의 DPAPI 파일"]
        C2 --> C3["접속 · 읽기 전용 연결: SELECT 외 차단"]
        C3 --> C4{"정체 확인<br/>@@SERVERNAME·DB 이름 = 등록 정보<br/>스키마 있음 · 읽기 권한 있음"}
    end
    C1 -->|"등록 없음 · 스키마 지정 필요"| X1["멈춤: db add 또는 --schema 안내"]
    C2 -->|없음| X2["멈춤: cred set 안내"]
    C3 -->|"접속·로그인 실패"| X3["멈춤: 주소·포트·자격증명 확인 안내"]
    C4 -->|"다른 DB · 스키마 없음 · 권한 없음"| X4["멈춤: 무엇이 안 맞는지 알림"]

    C4 -->|통과| D1
    subgraph SC2["② export 경로 확인"]
        D1["경로 결정: --out → PC 설정 hmpdb.yml"] --> D2{"폴더를 만들 수 있고 쓸 수 있음?"}
        D2 -->|예| D3{"이미 export 한 폴더인가?<br/>manifest.json 있음"}
    end
    D1 -->|"경로 없음"| X5["멈춤: --out 또는 설정 안내"]
    D2 -->|아니오| X6["멈춤: 쓰기 불가"]
    D3 -->|"있음: 다른 DB·스키마의 export"| X7["멈춤: 다른 export 를 덮지 않음"]
    D3 -->|"없음 · 같은 DB·스키마"| E1

    subgraph SC3["③ export — 항상 스키마 전체"]
        E1["카탈로그 → 객체 모델<br/>표 처리: _hmpdb_ 표 제외 → types_file → 패턴 → 미분류<br/>칸: omit → hash → allow → 자동 omit"] --> E2["파일 쓰기 · 결정적 출력<br/>schema/ · data/ · state/ · manifest.json 검증 기준값<br/>이번에 만들지 않은 이전 파일은 지움"]
    end

    E2 --> V1
    subgraph SC4["④ export 결과 확인 — V1"]
        V1{"표 건수 · 객체 수 · 모듈 정의 해시<br/>민감 칸: omit 값 없음 · hash 는 해시만"}
        V1 -->|"표 건수 다름"| R1["그 표만 다시 읽기 · 최대 2회"]
        R1 -->|"여전히 다름"| K
        R1 -->|일치| K
        V1 -->|일치| K["결과·경고를 보고서·manifest 에 기록<br/>미분류 표 · 자동 omit 칸 · 변동 · 목록에만 있는 표"]
    end
    V1 -->|"객체 수·모듈 해시·민감 칸 불일치"| X8["멈춤: manifest 에 실패 기록<br/>이 export 는 commit 하지 말 것"]
    K --> END(["끝: 종료 코드 0, 경고 있으면 1<br/>안내: git 도구로 diff 확인 후 commit·push"])

    classDef stop fill:#fde2e2,stroke:#c0392b,color:#000
    classDef warn fill:#fff4cc,stroke:#b7950b,color:#000
    class X1,X2,X3,X4,X5,X6,X7,X8 stop
    class K warn
```

### 4-2. import 흐름 — 항상 전체

① DBMS 접속 정보 확인 → ② import 경로 확인 → ③ import → ④ import 결과 확인.
- import 는 export 경로의 스크립트로 대상 스키마를 전체 재구성한다. 일부 반영은 이 도구가 아니라 DB 도구로 한다.
- 규칙상 export 하지 않은 대상 데이터(구조만 표의 데이터, omit·hash 칸 값, keep_rows 행)와 exclude 표는 유지한다(§6-2).
- `role` 에 `target` 이 있는 DB 에만 쓴다.
- 빨간 칸은 멈추는 곳으로, 종료 코드는 2 다. 노란 칸은 경고 후 계속이며, 종료 코드는 1 이다.

```mermaid
flowchart TD
    S(["hmpdb import export 경로 DB [--target-schema 스키마]"]) --> C1

    subgraph SC1["① DBMS 접속 정보 확인"]
        C1["등록 정보 읽기 · 자격증명 읽기 · 접속<br/>export ① 과 같음"] --> C2{"정체 확인 · role 에 target ?<br/>대상 스키마 권한: CREATE·ALTER·DROP"}
        C2 -->|통과| C3{"호환성<br/>판 2016 SP1 이상 · 호환성 수준 · 기본 정렬"}
    end
    C1 -->|"등록·자격증명·접속 실패"| X1["멈춤: export 와 같은 안내"]
    C2 -->|"다른 DB · target 아님 · 권한 없음"| X2["멈춤: 쓰기 대상 아님"]
    C3 -->|"판 부족"| X3["멈춤: 무엇이 안 맞는지 알림"]
    C3 -->|"호환성 수준·정렬 다름"| W1["경고 후 계속"]

    C3 -->|통과| P1
    W1 --> P1
    subgraph SC2["② import 경로 확인"]
        P1{"폴더 · manifest.json 있음?"} -->|있음| P2{"manifest 의 export 결과 V1 = 통과·변동 ?"}
        P2 -->|예| P3{"파일 해시 = manifest 값 ?<br/>손상·손으로 고친 파일 확인"}
        P3 -->|같음| P4["대상 스키마 이름 결정<br/>--target-schema 가 없으면 원본 스키마 이름<br/>다르면 정의 안의 스키마 이름을 바꿈"]
    end
    P1 -->|없음| X4["멈춤: export 경로 아님"]
    P2 -->|"실패·없음"| X5["멈춤: 실패한 export 는 import 하지 않음"]
    P3 -->|다름| X6["멈춤: 바뀐 파일 목록 알림"]

    P4 --> F1
    subgraph SC3["③ import — 전체 재구성"]
        F1[/"대상 DB 별칭 직접 입력해 확인"/] -->|일치| F2["쓰기 전 대상의 현재 스키마를 export<br/>되돌림용 · out 폴더 아래"]
        F2 --> F3["보관: _hmpdb_hold_ 표<br/>structure_only 표 데이터 · omit·hash 칸 값 · keep_rows 행"]
        F3 --> F4["대상 스키마 객체 DROP · 의존 역순<br/>exclude 표·대상 고유 객체는 drop_objects 규칙"]
        F4 --> F5["schema → data → 보관 값 되돌림 → FK → 모듈 → state<br/>→ 보관 표 삭제"]
    end
    F1 -->|"다름 · 입력 없음"| X7["멈춤: 확인 안 됨 · 쓰지 않음"]
    F2 -->|실패| X8["멈춤: 쓰지 않음"]
    F5 -->|"실행 중 실패"| X9["멈춤: 보관 표를 남기고 위치 보고<br/>F2 의 export 로 다시 import 안내"]

    F5 --> V2
    subgraph SC4["④ import 결과 확인 — V2"]
        V2{"manifest 와 비교<br/>객체 수 · 객체 해시 · 모듈 해시·줄 수<br/>표 건수·체크섬 · 시퀀스 ≥ 원본<br/>규칙상 차이는 따로 셈"}
    end
    V2 -->|"완전 일치"| OK(["종료 코드 0"])
    V2 -->|"규칙상 차이 · 경고만"| OK1(["종료 코드 1 · 보고서"])
    V2 -->|불일치| NG(["종료 코드 2 · 보고서<br/>F2 의 export 로 되돌리는 방법 안내<br/>자동으로 되돌리지 않음"])

    classDef stop fill:#fde2e2,stroke:#c0392b,color:#000
    classDef warn fill:#fff4cc,stroke:#b7950b,color:#000
    class X1,X2,X3,X4,X5,X6,X7,X8,X9,NG stop
    class W1 warn
```

---

## 5. 규칙 파일 (DB·스키마별)

```yaml
db: { alias: sqlh-1434-ERP, host: 192.168.1.170, port: 1434, database: ERP, schema: HMP, expect_server: sql-h }
role: [source, target]          # source = export 만 · target = 쓰기 허용 (없으면 apply/restore 거부)
tables:
  types_file: rules/HMP.table_types.csv     # 표 → 유형 목록 (table,type_code). 분류 문서 CSV 에서 한 번 만들고 이후 사람이 관리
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
  hash: []                                  # §3-3 hash 처리 칸 (값 대신 SHA-256 · 같은지만 비교 · 복원 때 대상 값 유지)
  auto_omit_patterns:                       # 위 omit 에 없는 칸 중 이름이 걸리면 자동 omit + 경고
    ["(?i)passw", "(?i)secret", "(?i)api_?key", "(?i)credential_(json|config|key)", "(?i)private_key|key_pem",
     "(?i)(^|_)token(_value|_data)?_?$", "(?i)rrno", "(?i)account_no", "(?i)birth_date",
     "(?i)phone|mobile$|tel_no", "(?i)email", "(?i)representative_address"]
  allow: ["security_policy.password_*", "http_policy.cors_allow_credentials", "service.mobile_mode"]  # 오탐 — 자동 omit 하지 않음
sync:
  delete_rows: report_only        # 원본에 없는 대상 행: report_only | apply
  drop_objects: report_only       # 원본에 없는 대상 객체
  keep_rows:                      # 대상에서 덮지 않을 행 (사용자 지정 · 예시)
    - { table: datasource, where: "profile = 'local'" }
```

**표 처리를 정하는 순서** — export 때마다 Python 이 규칙 파일만 보고 결정적으로 정한다. AI 나 사람의 판단은 실행 중에 끼지 않는다.

0. 도구가 만드는 표(이름이 `_hmpdb_` 로 시작 — 보관 표 `_hmpdb_hold_*`, DROP 전 백업 표 `_hmpdb_drop_*`)는 규칙과 상관없이 늘 **제외**한다. 남아 있으면 보고서에 경고한다(§6-2 실패 뒤 남은 보관 표에는 omit·hash 칸의 원래 값이 들어 있기 때문).
1. `types_file` 목록에 있으면 그 유형의 `type_action`.
2. 없으면 `patterns` 를 위에서부터 맞춰 본다. 패턴은 이름만으로 확실한 것만 둔다. `*_history`·`test_*` 는 넣지 않는다 — `approval_line_history`(결재 이력, 업무 데이터)나 `test_scenario`(시험 정의)처럼 데이터를 보관해야 하는 표가 걸리기 때문이다.
3. 그래도 없으면 **미분류**다.
   - 행 수가 `max_rows`(5만) 이하이면 **구조+데이터**로 export 한다.
   - 5만을 넘으면 **구조만** export 한다. 새로 생긴 큰 표는 대개 로그성이고, 한 번 push 하면 저장소에서 지우기 어렵기 때문이다.
   - 미분류 표가 커져 5만을 넘으면 그 commit 에서 데이터 파일이 빠진다. 앞선 데이터는 이력에 남는다.
4. 칸은 모든 표에 같은 규칙을 쓴다. 순서는 `omit` → `hash` → `allow` → 자동 omit 이다. `omit` 에 있으면 뺀다. `hash` 에 있으면 해시로 바꾼다. `omit`·`hash`·`allow` 어디에도 없는데 `auto_omit_patterns` 에 걸리면 **자동 omit** 하고 경고한다. 이미 분류된 표에 새로 생긴 민감 칸도 이렇게 걸러진다.
5. 경고(§6-3 V1)를 본 사람이 `types_file` 에 한 줄을 넣거나 `allow` 에 오탐을 넣고 commit 하면, 다음 export 부터 반영된다. 새 표를 어떤 유형으로 볼지 Claude 에게 물어 정하는 것은 이 규칙 파일 수정을 돕는 일이다. export 실행 경로에는 들어가지 않는다.

`types_file` 은 같은 스키마(HMP)를 쓰는 등록 DB 모두가 함께 쓴다. 목록에만 있고 DB 에 없는 표는 보고서에 「목록에만 있음」으로 알린다.

- 앱 의미는 도구가 판단하지 않는다. 덮으면 안 되는 행은 사용자가 `keep_rows` 로 지정한다. 예를 들어 1434·23302 의 `HMP.datasource` local 행은 각자 자기 서버를 가리키므로, 지정하지 않고 동기화하면 덮인다. 새로 등록한 DB 에도 이런 행이 있을 수 있다. 도구는 이런 「서버마다 다른 행」의 후보를 첫 `diff` 보고서에 따로 모아 보여 준다.
- `role` 에 `target` 이 없는 DB 에는 `apply`·`restore` 가 실행되지 않는다. `plan`·`diff`·`verify` 는 대상에 쓰지 않으므로 그런 DB 에도 돌려 미리 볼 수 있다. 처음에는 1434 를 `source` 만으로 둘 것을 제안한다(§10 결정 5).

### 5-1. DB 등록 — 1434·23302 밖의 어떤 DB 든

이 도구의 목적은 다른 컴퓨터의 DB 와 동기화하는 것이다. 그래서 대상을 두 DB 로 한정하지 않는다. 다른 PC·서버에 있는 SQL Server DB 의 HMP 스키마도 등록하면 같은 방식으로 export·import·동기화한다. 코드에는 특정 DB 의 주소·이름을 넣지 않는다.

**등록 절차 (`db add`)**

1. 접속해서 다음을 읽어 보여 준다.
   - `@@SERVERNAME` · `DB_NAME()`
   - 판 `SERVERPROPERTY('ProductVersion')` · 에디션
   - DB 기본 정렬 · 호환성 수준
   - 스키마가 있는지, 있으면 표·모듈·시퀀스 수
   - 접속 계정의 권한: 읽기 / 스키마 ALTER·CREATE TABLE·모듈 생성 / CREATE SCHEMA
2. 사람이 확인하면 `rules/<별칭>.<스키마>.yml` 을 만든다.
   - `expect_server`·`database` 는 1에서 읽은 값으로 채운다.
   - `role` 은 `[source]` 로 시작한다. 쓰기 대상으로 열려면 사람이 `target` 을 직접 넣는다.
3. 규칙 파일을 commit 한다. 이후에는 어느 PC 에서 클론해도 같은 별칭으로 쓴다. 자격증명만 PC 마다 `cred set <별칭>` 으로 등록한다(§7).

**별칭**: `<서버 약칭>-<포트>-<DB>` (예: `sqlh-1434-ERP`). 소문자·숫자·`-` 만 쓴다. 별칭은 저장소 폴더 이름이자 태그 `backup/<별칭>/…` 의 일부다. 한 번 정하면 바꾸지 않는다.

**PC 마다 다른 접속 주소**: 같은 DB 라도 PC 에 따라 닿는 주소가 다를 수 있다. 예를 들어 그 DB 가 있는 PC 에서는 `localhost` 로 접속한다. 규칙 파일의 host·port 는 기본값이고, PC 설정 파일의 `dbs:` 에서 접속 주소만 바꿀 수 있다(§8-1). 정체 확인값(`expect_server`·`database`)은 바꿀 수 없다. 그래서 주소를 잘못 적으면 접속 단계에서 멈춘다.

**호환성 검사** — `db check <대상> <원본>` 과 매번 `plan`·`restore` 직전에 원본(manifest)과 대상을 비교한다.

| 검사 | 기준 | 다르면 |
|---|---|---|
| SQL Server 판 | 대상이 2016 SP1 이상(`CREATE OR ALTER`). 원본 export 에 쓰인 기능(형식·문법)을 대상 판이 지원해야 함 | 멈춤 |
| 호환성 수준 | 대상 DB 호환성 수준 ≥ 원본 | 경고 (모듈이 쓰는 함수·문법이 대상에서 안 될 수 있음 — 적용 시 실패하면 그 객체 단위로 되돌림) |
| DB 기본 정렬 | 같음 | 경고. 칸 정렬은 DDL 에 항상 적으므로(§3-1) 표는 원본과 같게 만들어진다. 다만 임시 표·변수와 비교하는 모듈에서 정렬 충돌이 날 수 있다 |
| 권한 (대상) | 스키마 ALTER · CREATE TABLE/VIEW/FUNCTION/PROCEDURE · 시퀀스 생성. 스키마가 없으면 CREATE SCHEMA | 멈춤 (무엇이 없는지 알림) |
| 대상 스키마 | 있음 | 없으면 증분 `apply` 는 할 수 없고 `restore --full` 만 가능 (안내) |

**다른 이름의 스키마로**: `plan`·`restore` 에 `--target-schema <이름>` 을 주면 원본 스키마 이름을 그 이름으로 바꿔 만든다. 모듈 정의 안의 `[HMP].` 같은 스키마 이름도 같은 규칙으로 바꾼다(§6-3 의 해시 비교도 같은 규칙). 대상 스키마도 하나의 등록 대상이다. 그래서 먼저 `db add <별칭> --schema <이름>` 으로 등록해 `rules/<별칭>.<이름>.yml` 이 있어야 한다. 쓰기 전 자동 backup 도 이 규칙 파일로 그 스키마를 백업한다. 등록이 없으면 멈추고 `db add` 를 안내한다. 스키마가 아직 DB 에 없어도 등록할 수 있다.

**처음 동기화하는 대상**
- 대상이 비어 있으면(스키마 없음) `restore --full` 로 만든다.
- 대상이 원본의 복사본이 아니라 따로 쌓여 온 DB 이면 첫 `plan` 의 차이가 매우 크다. 대상에만 있는 행·객체는 기본이 「보고만」이라 지워지지 않는다. 하지만 키가 같은 행은 원본 값으로 덮인다(UPDATE).
- 그래서 처음에는 `backup <대상>` 으로 대상의 현재 상태를 저장소에 먼저 남긴다. 그다음 `diff` 보고서를 보고 `keep_rows` 를 정한 뒤 `plan` 한다.

---

## 6. 동기화 방식

### 6-1. 증분 (`plan` → `apply`)

1. 원본 시점의 스크립트를 읽어 객체 모델과 행 집합(PK → 행 해시)을 만든다.
2. 대상 DB 를 읽어 같은 모델을 만든다. 빠른 거르기를 먼저 한다. manifest 의 표별 `COUNT` 와 체크섬이 대상과 같으면 그 표는 건너뛴다. 대상 체크섬은 manifest 와 같은 칸 목록(export 한 칸, `omit`·`hash` 칸 제외)으로 `CHECKSUM_AGG(BINARY_CHECKSUM(칸…))` 을 계산한다. 체크섬은 우연히 같을 수 있으므로 `plan --full-compare` 를 주면 거르기 없이 모든 행을 비교한다. 얼마나 자주 쓸지는 실행하는 쪽이 정한다(결정 6).
3. 차이를 스크립트로 만든다.

| 차이 | 문장 | 기본 |
|---|---|---|
| 새 표·칸·시퀀스·함수 | CREATE · ALTER ADD · CREATE OR ALTER | 적용 |
| 칸 넓힘 · NULL 허용 | ALTER COLUMN (걸린 인덱스·제약은 지웠다 다시 만듦) | 적용 |
| 칸 좁힘·형식 변경 | 들어가는지 먼저 검사 | 승인 시 |
| 원본에 없는 객체·칸 | DROP (적용 전 같은 스키마의 백업 표 `_hmpdb_drop_<표>_<yyyymmddhhmmss>` 로 복사) | 보고만 |
| 원본에만 있는 행 | INSERT | 적용 |
| 값이 다른 행 | UPDATE (키 기준) | 적용 |
| 대상에만 있는 행 | DELETE | 보고만 |
| PK 없는 표 | 표 데이터 통째 교체 | 승인 시 |
| 시퀀스 현재값 | 대상 값이 원본보다 작을 때만 올림. 내리지 않음 | 적용 |
| `structure_only` 표 | 구조만 비교한다. 행은 비교·INSERT·UPDATE·DELETE 하지 않는다 | 대상 행 유지 |
| `exclude` 표 | 비교하지 않는다. 「원본에 없는 객체」로 보지 않으므로 DROP 하지 않는다 | 유지 |
| `omit` 칸 | 비교·INSERT·UPDATE 에서 뺀다. 새 행은 NULL 또는 DEFAULT | 대상 값 유지 |
| `hash` 칸 | 대상 값을 같은 방식으로 해시해 비교만 한다. 다르면 보고서에 적고 쓰지 않는다 | 대상 값 유지 |

4. 되돌리기 스크립트를 같이 만든다. 추가한 행은 삭제하고, 바꾼·지운 행은 이전 값으로 되돌리고, 새로 만든 객체는 DROP 한다. 바꾼 객체·칸(CREATE OR ALTER 한 모듈, ALTER COLUMN 한 칸)은 plan 때 대상 정의로 되돌린다. DROP 한 객체·칸은 다시 만들고 `_hmpdb_drop_` 표에서 데이터를 되돌려 넣는다. sync 스크립트 머리에는 원본 시점(commit)·대상 별칭·스키마·스키마 이름 바꿈 규칙·plan 때 표별 해시·plan 때 쓴 대상 규칙 중 판정에 쓰는 부분(`role`·`keep_rows`·`delete_rows`·`drop_objects`·칸 규칙)의 내용과 규칙 파일 전체의 해시를 적는다. 승인이 필요한 항목(칸 좁힘·형식 변경, PK 없는 표 통째 교체, 규칙이 `report_only` 인 DROP·DELETE)은 같은 폴더의 승인 파일 틀 `approve_<sync 스크립트 이름>.yml` 에 모두 `approve: false` 로 적는다. 사람은 실행할 항목만 `true` 로 바꾼다.
5. `apply` 는 먼저 sync 스크립트 머리를 읽는다. 거기서 대상 별칭·스키마를 알아야 규칙 파일·자격증명·접속을 정할 수 있기 때문이다. 그다음 그 commit 의 manifest 를 저장소에서 읽는다. 로컬 저장소에 그 commit 이 없으면 멈춘다. 이어서 대상 규칙 파일 → 자격증명 → 접속 순서로 진행하고, 접속한 DB 가 스크립트의 대상과 같은지 확인한다. 승인 파일은 sync 스크립트와 같은 폴더의 같은 이름 파일을 읽는다. 다른 파일을 쓰려면 `--approve <파일>` 로 준다. 승인 파일이 없으면 승인 항목은 하나도 실행하지 않는다. 쓰기 전 자동 `backup` 은 원격을 받아 규칙 파일이 바뀔 수 있으므로, 그 뒤 대상 규칙 파일을 다시 읽어 sync 스크립트 머리에 적힌 plan 때 규칙과 항목별로 비교한다(plan 과 apply 사이 어느 때 바뀌었든 잡힌다). `role` 에서 `target` 이 빠졌거나 등록이 사라졌으면 멈춘다. `keep_rows`·`delete_rows`·`drop_objects`·칸 규칙이 바뀌었으면 멈추고 다시 `plan` 하라고 안내한다. 그 밖의 규칙(`types_file`·`patterns` 등)만 바뀌었으면 보고서에 적고 계속한다. 적용 직전 대상 해시를 다시 확인하고, `plan` 뒤에 대상이 바뀐 표는 적용하지 않고 보고한다. 트랜잭션은 DDL 은 객체 단위, 데이터는 표 단위로 묶는다.
6. 실행이 끝나면 되돌리기 스크립트를 **실제 적용한 단위만** 담도록 다시 쓴다. plan 뒤 바뀌어 건너뛴 표, 승인하지 않은 항목, 실패해서 이미 되돌린 단위는 빼고 보고서에 목록으로 적는다. 그래야 되돌릴 때 적용하지 않은 표를 plan 때 값으로 덮지 않는다.

**실측 예**(판 3, 1434 → 23302): 새 표 57(백업 5 포함) · 새 칸 40 · NULL 허용 변경 1 · 새 함수 8 · 바뀐 함수 1 · 새 시퀀스 15 · `label` +56,769 · `message` +10,036 · `config` +3,240. 바뀌지 않은 표 수백 개는 체크섬으로 건너뛰므로 증분이 전체 복원보다 훨씬 가볍다. 이것이 사용자가 말한 「오버헤드 감소」다.

### 6-2. 전체 (`restore --full`)

- 원본 시점에 있는 객체를 통째로 다시 만든다. 다만 규칙상 export 하지 않은 것은 §3-3 약속대로 대상 것을 유지한다.

| 대상에 있는 것 | 처리 |
|---|---|
| `exclude` 표(백업 사본 등) | 지우지 않는다 |
| 원본에 없는 대상 고유 객체 | `drop_objects: report_only`(기본)이면 지우지 않고 보고. `apply` 로 둔 대상이면 백업 표 `_hmpdb_drop_<표>_<yyyymmddhhmmss>` 로 복사한 뒤 DROP |
| 다시 만드는 표에 딸린 대상 고유 칸·트리거·인덱스·제약 | 대상 고유 객체와 같은 `drop_objects` 규칙. `report_only` 면 정의와 칸 값(PK 로)을 보관했다가 다시 만든 표에 붙여 되돌린다. `apply` 면 `_hmpdb_drop_` 표로 복사한 뒤 없앤다. 어느 쪽이든 보고서에 적는다 |
| `data` 표의 대상에만 있는 행(`keep_rows` 아님) | 통째 재구성이므로 없어진다. `restore --full` 에서는 대상 별칭을 직접 입력하는 확인이 이 통째 교체의 승인이다(§7) |
| `structure_only` 표 | 구조가 원본과 같으면 그대로 둔다(데이터 유지). 다르면 데이터를 보관 표로 옮기고, 다시 만든 뒤 같은 이름의 칸만 되돌려 넣는다 |
| `data` 표의 `omit`·`hash` 칸 값 | PK 로 보관했다가 다시 만든 표에 되돌려 넣는다. 새 행은 NULL 또는 DEFAULT. PK 없는 표는 짝지을 수 없으므로 NULL/DEFAULT 로 두고 보고한다 |
| `keep_rows` 행 | 보관했다가 data 를 넣은 뒤 되돌려 넣는다(원본 행보다 우선) |

- 순서: ① 보관(보관 표 `_hmpdb_hold_<표>` 를 같은 스키마에 만듦) → ② 남기는 객체(`exclude` 표·대상 고유 객체·그대로 두는 `structure_only` 표)가 다시 만들 객체를 가리키는 FK·SCHEMABINDING 은 먼저 떼어 두고, 다시 만들 객체를 의존 역순으로 DROP → ③ `schema` → ④ `data` → ⑤ 보관 값 되돌림(대상 고유 칸은 ALTER ADD 뒤 값 되돌림) → ⑥ `foreign_keys`, ② 에서 떼어 둔 FK·보관한 대상 고유 인덱스·제약 다시 붙임(못 붙이면 보고. 원본 인덱스는 표 파일에 있으므로 ③ 에서 만든다) → ⑦ 모듈(떼어 둔 SCHEMABINDING·보관한 대상 고유 트리거 포함) → ⑧ `state`(시퀀스 현재값) → ⑨ 보관 표 삭제.
- 중간에 실패하면 보관 표를 지우지 않고 남겨 둔다. 보고서에 그 위치를 적는다. 보관 표는 `_hmpdb_` 로 시작하므로 그 대상의 다음 backup 에서 늘 제외되고 경고로 알린다(§5 0).
- 대상 DB 별칭을 직접 입력해 확인해야 실행된다. `role: target` 이 아니면 거부한다.
- 실행 전에 대상의 현재 상태를 자동으로 `backup` 한다. 잘못 덮으면 그 commit 으로 다시 `restore` 한다. backup 이 원격을 받아 규칙 파일이 바뀌었으면 대상 규칙 파일을 다시 읽고, 바뀐 규칙으로 보관·DROP 을 정한다(`target` 이 빠졌으면 멈춤). 대상 스키마가 아직 없으면 백업할 것이 없으므로 건너뛰고 보고서에 적는다.
- 실행 뒤 V2 검증(§6-3)을 반드시 돌린다. 불일치가 있으면 보고서와 함께 직전 `backup` commit 을 알려 준다. backup 을 건너뛴 경우에는 그 사실과 새로 만든 스키마를 알린다.

### 6-3. 검증 — 원본과 건수·정의를 맞춰 본다

export 는 「파일이 원본을 빠짐없이 담았나」, import(`apply`·`restore`)는 「대상이 원본 시점과 같아졌나」를 매번 확인한다. 기준값은 export 때 manifest 에 남긴다.

**manifest 에 남기는 기준값**

| 항목 | 내용 |
|---|---|
| 표별 건수 | `COUNT_BIG(*)` · 파일에 쓴 행 수 |
| 표별 체크섬 | export 한 칸만으로 계산한 `CHECKSUM_AGG(BINARY_CHECKSUM(…))` (`omit`·`hash` 칸은 빼고 계산 — 대상 값을 유지하는 칸이므로. 대상도 같은 칸 목록으로 계산한다) |
| 표별 규칙 | `data` / `structure_only` / `exclude` / `omit` 칸 목록 — 건수 비교에서 빼야 할 것을 알기 위해 |
| 객체 유형별 개수 | 표 · 칸 · 뷰 · 스칼라/인라인/테이블 함수 · 프로시저 · 트리거 · 시퀀스 · 인덱스 · PK/UK · FK · CHECK · DEFAULT · 사용자 형식 |
| 객체별 해시 | 도구가 만든 객체 파일(`tables/<표>.sql` 등)의 SHA-256 |
| 모듈별 정의 해시·줄 수 | 프로시저·함수·뷰·트리거의 `sys.sql_modules.definition` 을 정규화(줄바꿈 LF 통일 · 줄 끝 공백 제거 · 끝 빈 줄 제거)한 뒤 SHA-256 과 줄 수 |

**모듈의 일치는 해시로 판정한다.** 줄 수는 보고서에서 차이의 크기를 보여 주는 참고값이다. 조건 하나만 바뀌면 줄 수가 같아도 해시는 달라진다. 다른 스키마 이름으로 복원할 때(예: 시험 스키마 `HMP_T`)는 import 가 정의 안의 스키마 이름을 바꾸는 것과 같은 규칙으로 바꾼 뒤 해시를 비교한다.

**V1 — export 직후 (`export`·`backup`)**

| 검사 | 방법 | 실패하면 |
|---|---|---|
| 표 건수 | 읽기 전 `COUNT_BIG` = 파일에 쓴 행 수 = 읽은 뒤 `COUNT_BIG` | 그 표만 다시 읽는다(2회까지). 그래도 다르면 export 중에 쓰기가 있었던 것이므로 manifest 에 「변동」으로 표시하고 경고하며 commit 은 한다 |
| 객체 수 | 카탈로그의 유형별 개수 = 만든 객체 파일 수 (규칙상 제외는 빼고) | **도구 결함 → commit 하지 않고 멈춤** |
| 모듈 정의 | 파일에 쓴 모듈 본문의 해시 = `sys.sql_modules` 정의의 해시 | **commit 하지 않고 멈춤** |
| 민감 칸 | `omit`·자동 omit 칸 이름이 데이터 파일에 없음 · `hash` 칸에 원래 값이 없고 해시만 있음 | **commit 하지 않고 멈춤** |
| 미분류 표 (§5) | `types_file`·`patterns` 어디에도 없는 표 | 경고. 표 이름 · 행 수 · MB · 칸 목록 · 적용한 처리(구조+데이터 / 5만 초과로 구조만) · 자동 omit 한 칸을 `CHANGES.md` 와 보고서에 적고 commit 은 한다 |
| 자동 omit 칸 (§5) | `auto_omit_patterns` 에 걸려 뺀 칸 | 경고. 표·칸 이름을 적고 commit 은 한다 |

**V2 — import 뒤 (`apply`·`restore --full`) · `verify` 명령도 같은 검사**

대상 DB 를 다시 읽어 원본 시점의 manifest 와 비교한다.

| 검사 | 기대값 |
|---|---|
| 객체 유형별 개수 | 원본과 같음. 단 `drop_objects: report_only` 로 남긴 대상 고유 객체는 「대상에만 있음」으로, 도구가 만든 `_hmpdb_` 표(DROP 전 백업 표·남은 보관 표)는 「규칙상 차이」로 따로 셈. `exclude` 표는 manifest 에 없으므로 대상에서도 빼고 센다 |
| 객체별 해시 | 대상에서 같은 생성기로 만든 객체 파일 해시 = manifest 값. `report_only` 로 남긴 대상 고유 칸·인덱스·제약이 붙은 표는 그것을 뺀 정의로 해시를 만들어 비교하고, 남긴 것은 「규칙상 차이」로 보고 |
| 모듈 정의 해시·줄 수 | 해시가 같음. 다르면 원본/대상 줄 수와 다른 줄의 diff 를 보고서에 붙임 |
| 표 건수·체크섬 (`data` 표) | `restore --full`: 건수와 체크섬이 원본과 같음. 단 그 대상에 `keep_rows` 가 있는 표는 표 체크섬 대신 행 단위로 비교하고, `keep_rows` 조건에 맞는 행은 빼고 본다. 증분 `apply`: 원본 행이 모두 있고 값이 같음. `keep_rows`·`delete_rows: report_only` 로 남긴 대상 행은 「규칙상 차이」로 따로 셈 |
| `structure_only` 표 | 건수는 비교하지 않음(구조만 비교) |
| `exclude` 표 | 비교하지 않음(manifest 에 없음) |
| 시퀀스 현재값 | 대상 값 ≥ 원본 값 |

`apply` 의 V2 가 불일치이면 되돌리기 스크립트(실제 적용한 단위만 담은 것, §6-1 6) 위치를, `restore` 이면 직전 `backup` commit 을 함께 알려 준다. 자동으로 되돌리지는 않는다.

**보고서와 종료 코드**

- `<out>/verify_<별칭>_<yyyymmdd-hhmm>.md` 와 같은 내용의 `.json` 을 만든다(`<out>` 은 §8-1).
- 요약 표에는 객체 유형별로 원본·대상 개수와 결과를 적는다. 이어서 표 불일치 목록(원본 건수 · 대상 건수 · 차이 · 체크섬 · 사유)과 모듈 불일치 목록(원본 줄 · 대상 줄 · 해시)을 붙인다.
- 사유는 넷 중 하나로 적는다: **규칙상 차이**(`exclude`·`structure_only`·`keep_rows`·보고만 설정 · `hash` 칸 값 다름 · 승인하지 않은 항목 — 승인 파일에서 `true` 가 아닌 좁힘·형식 변경·통째 교체·DROP·DELETE · 도구가 만든 `_hmpdb_` 표. `apply` 의 V2 는 승인 파일을 읽어 구분한다) · **export 중 변동**(V1 표시) · **plan 뒤 변경으로 건너뜀**(`apply` 직전 재확인에서 빠진 표 — 다시 `plan` 하라고 안내) · **불일치**.
- 종료 코드: `0` 완전 일치 · `1` 규칙상 차이, 변동, plan 뒤 변경으로 건너뜀, 미분류 표·자동 omit 칸·「목록에만 있음」·호환성 수준·정렬 경고만 있음 · `2` 불일치 또는 실행 중 멈춤(경로·등록·자격증명·접속·정체·호환성·원격·push 실패 등, §4-1·§4-2 의 빨간 칸). 작업 스케줄러와 사람이 이 값으로 성공 여부를 판단한다.

---

## 7. 안전장치

| 장치 | 내용 |
|---|---|
| 서버 확인 | 접속할 때마다 `@@SERVERNAME`·DB 이름이 규칙 파일의 `expect_server`·`database` 와 같은지 확인. 다르면 멈춤. 등록하지 않은 DB 에는 어떤 명령도 실행하지 않음 (1433 은 1434 와 다른 DB 다 — 판 3 실측) |
| 새 DB 는 읽기만 | `db add` 로 등록한 DB 는 `role: [source]` 로 시작. 쓰기 대상은 사람이 규칙 파일에 `target` 을 넣고 commit 해야 열림 |
| 호환성 | `plan`·`restore` 직전 판·호환성 수준·정렬·권한 검사 (§5-1) |
| 원본 읽기 전용 | export 연결로는 SELECT 외 문장을 보내지 않음(실행 직전 검사). hmp 계정에는 쓰기 권한도 있기 때문 |
| 쓰기 대상 제한 | `role: target` 인 DB 에만 `apply`·`restore` |
| 파괴·승인 작업 | 증분(`apply`): DROP·DELETE·PK 없는 표 통째 교체·칸 좁힘·형식 변경은 기본 실행하지 않음. 승인 파일(`approve_<sync 스크립트 이름>.yml`, §6-1)에 항목별로 `true` 로 적거나, DROP·DELETE 는 그 대상 DB 의 규칙 파일에서 `delete_rows`·`drop_objects` 를 `apply` 로 둔 경우에만 실행(규칙 파일 변경도 commit 으로 이력이 남음). 전체(`restore --full`): 대상 별칭 직접 입력이 통째 교체(대상에만 있는 행 삭제 포함)의 승인이다. 대상 고유 객체 DROP 만 `drop_objects` 규칙을 따름 |
| 적용 전 백업 | `apply`·`restore` 전에 대상의 현재 상태를 자동 `backup` (commit). backup 이 실패하면 쓰지 않음. `restore` 대상 스키마가 아직 없으면 백업할 것이 없어 건너뛰고 보고 |
| 자격증명 | DB 계정과 git 토큰은 hcc 와 같은 DPAPI 암호 파일(`%USERPROFILE%\.hmp\hmpdb-*.dat`)이나 Windows 자격 증명 관리자에 둔다. 규칙 파일·설정 파일·로그·저장소·git 원격 주소에 넣지 않음. DPAPI 파일은 만든 PC·Windows 사용자에서만 풀리므로 다른 PC 로 복사하지 않고, PC 마다 `cred set` 으로 한 번 등록한다 |
| 민감 칸 | §3-3 규칙 · 저장소 비공개 |

---

## 8. 프로그램 구성

```text
hmpdb/
  hmpdb.py         명령 해석 (§4)
  conn.py          접속 · 서버 확인 · 읽기 전용 강제 · 자격증명(DPAPI) · PC 별 접속 주소
  dbreg.py         DB 등록(`db add`·`db list`) · 호환성 검사(`db check`) (§5-1)
  catalog.py       카탈로그 → 객체 모델
  ddl.py           객체 모델 → 결정적 CREATE 문 (객체당 파일)
  data.py          결정적 데이터 export · 리터럴 · 해시 버킷
  model_load.py    스크립트 폴더 → 객체 모델·행 집합 (diff·plan 의 원본 쪽)
  diff.py          DDL·데이터 비교 → 차이 목록
  plan.py          차이 → sync/rollback 스크립트
  runner.py        GO 분할 실행 · 트랜잭션 · 적용 전 재확인
  verify.py        manifest 기준값 생성 · V1(export 직후) · V2(import 뒤) 검증 (§6-3)
  gitops.py        commit · tag · push · CHANGES.md
  report.py        보고서
```

- 실행하는 PC 에 필요한 것: Python 3(작성 PC 는 3.14) · pymssql(작성 PC 는 2.4.2) · PyYAML · git. 다룰 DB 와 git 원격에 네트워크로 닿아야 한다. 외부 패키지는 pymssql 과 PyYAML 둘이다.
- 작성 PC 에서 확인한 것: Python 3.14 + pymssql 2.4.2 · git 2.53 · Gitea 1.24.7(git.hmplus.io 접속).
- 실행 주기·시각은 고정하지 않는다(결정 6). 도구에는 스케줄이 없다. 각 명령은 한 번 실행하고 끝난다. 언제 몇 번 돌릴지는 실행하는 PC 에서 정한다.
  - 사람이 필요할 때 `backup <별칭>` 을 직접 실행할 수 있다.
  - Windows 작업 스케줄러 등 그 PC 의 스케줄러에 `backup <별칭>` 을 원하는 주기로 등록할 수 있다. `README.md` 에 등록 예시를 둔다.
  - 스케줄러는 종료 코드(§6-3)로 성공·경고·실패를 판단한다.
- 여러 PC 가 같은 저장소를 쓰므로 `backup` 은 원격과 두 번 맞춘다.
  - **시작할 때**: 이번에 다시 만들 `<별칭>/<스키마>/` 폴더의 commit 안 된 변경(앞서 멈춘 backup 이나 `export` 만 한 결과)은 HEAD 로 되돌리고 보고서에 적는다. 이 폴더는 이번 export 가 통째로 다시 쓰기 때문이다. 그다음 원격을 받는다. 로컬이 뒤처져 있으면 fast-forward 한다. 그러면 다른 PC 가 올린 규칙 파일(`types_file`·`allow` 등)이 이번 export 에 반영된다. 로컬이 앞서 있으면(전에 push 하지 못한 commit) 그대로 계속하고, 마지막 push 때 함께 올린다. 로컬이 원격과 갈라졌거나 그 폴더 밖에 commit 안 된 변경이 있으면 멈춘다.
  - **commit 직전**: 다시 받아 본다. export 하는 동안 다른 PC 가 push 해서 더 최신 commit 이 생겼으면 commit·push 하지 않고 멈춘다. 다시 실행하면 시작 단계에서 그 폴더를 되돌리고 그 commit 을 받은 뒤 그 위에 쌓는다.
  - commit 은 그 `<별칭>/<스키마>/` 폴더만 담는다. 규칙 파일 변경은 사람이 따로 commit 한다.
  - **갈라졌을 때**: push 가 다른 PC 와 겹쳐 거부되었거나, 로컬이 앞선 채로 시작했는데 원격도 바뀌었으면, 다음 실행의 시작 단계에서 갈라짐으로 멈춘다. 이때 `backup <별칭> --drop-unpushed` 로 다시 실행한다. 로컬에만 있는 commit 이 모두 이 도구의 backup commit 이면, 그 commit 과 태그를 버리고 원격에 맞춘 뒤 새로 export 한다. 버려지는 것은 push 되지 못한 중간 시점뿐이고, 이번 export 가 그보다 최신이다. 로컬에만 있는 commit 중에 사람이 만든 것이 있으면 버리지 않고 멈춘다.
  - 순서: 대상 (별칭, 스키마)를 먼저 정한다(등록 확인·`--schema`). 로컬 저장소에 등록이 없으면 멈추고 「다른 PC 에서 등록했으면 저장소를 받은 뒤(`git pull`) 다시 · 아니면 `db add`」라고 안내한다. 이미 원격에 있는 등록을 이 PC 에서 다시 만들면 갈라지기 때문이다. 그다음 그 폴더를 되돌리고, 원격을 받은 뒤 규칙 파일 내용을 읽는다. fast-forward 로 규칙 파일이 바뀌었으면 바뀐 내용을 읽는다. 그 스키마의 등록이 사라졌으면 멈춘다.

### 8-1. 소스 위치와 실행 경로

**도구 소스** — 작업공간은 아래 폴더다(결정 8). erp·erp-h 저장소에는 두지 않는다.

```text
D:\root\docs\DEV\vsc_workspaces\hmp202061112-hmpcoms\hmp20261116A\works\2026\202612\20261209\dev\
  hmpdb\            패키지 (§8 의 모듈)
  tests\            시험 (§9-1)
  hmpdb.example.yml PC 설정 파일 예시 (값 없음)
  README.md         설치 · 설정 · 명령 사용법
```

**실행 경로는 고정하지 않는다.** export·import 는 어느 PC 에서든 돌릴 수 있다. 그래서 백업 저장소의 로컬 경로, 원격 주소, 산출물 폴더를 코드에 박지 않는다. 값은 아래 순서로 정한다.

1. 명령 옵션 `--repo` · `--out` · `--remote`
2. 그 PC 의 설정 파일 `%USERPROFILE%\.hmp\hmpdb.yml`
3. 둘 다 없으면 멈추고 무엇이 없는지 알린다. `out` 만은 기본값으로 현재 폴더의 `out\` 을 쓴다.

```yaml
# %USERPROFILE%\.hmp\hmpdb.yml — PC 마다 하나 (자격증명은 넣지 않음)
repo: D:\work\db-schema-backup                 # 백업 저장소 로컬 클론 (예시)
remote: https://git.hmplus.io/hmplus/db-schema-backup.git   # 없으면 commit 만 하고 push 는 건너뜀. 보고서에 안내만 남기고 종료 코드에는 영향 없음 (예시)
out: D:\work\hmpdb-out                         # 동기화·되돌리기 스크립트, verify 보고서 (예시)
dbs:                                           # 이 PC 에서만 접속 주소가 다른 DB (선택 · §5-1)
  devpc-1433-ERPH: { host: localhost, port: 1433 }   # (예시) 정체 확인값은 규칙 파일 것을 그대로 씀
```

- 규칙 파일은 저장소 안 `rules/` 에 있으므로 PC 마다 따로 두지 않는다. `types_file` 처럼 규칙 파일 안의 경로는 저장소 루트 기준 상대 경로다.
- `out` 은 어느 git 저장소에도 넣지 않는다. 동기화 스크립트에는 대상에 넣을 데이터가 INSERT 문으로 들어 있다.
- `remote` 가 저장소에 이미 설정된 원격과 다르면 push 하지 않고 멈춘다. 다른 저장소에 잘못 push 하는 것을 막기 위해서다.
- manifest 의 「도구 판」에는 도구 소스의 판(`hmpdb/__init__.py` 의 버전)을 적는다. 어느 PC 에서 export 했는지 알 수 있게 PC 이름도 함께 적는다.

---

## 9. 작업 단계와 일정(추정)

| 단계 | 할 일 | 추정 |
|---|---|---|
| 0 | 결정(§10) 반영 · 규칙 파일 초안 · 분류 문서 CSV 에서 `types_file` 생성 · 민감 칸 목록 확정 · Gitea 저장소 생성 · 시험용 빈 스키마 확보 | 0.5일 |
| 1 | 접속·서버 확인·카탈로그 (`conn`·`catalog`) · DB 등록·호환성 검사 (`db add`·`db check`, §5-1) | 1.5일 |
| 2 | 결정적 DDL export (`ddl`) | 2일 |
| 3 | 결정적 데이터 export · 버킷 · 민감 칸 처리 (`data`) | 1.5일 |
| 4 | git 연동 · CHANGES.md · 태그 (`gitops`) | 1일 |
| 5 | 스크립트 → 모델 읽기 · 비교 · 증분/되돌리기 스크립트 (`model_load`·`diff`·`plan`) | 2.5일 |
| 6 | 실행기 · 전체 복원 · 안전장치 (`runner`·`restore`) | 1.5일 |
| 6a | 검증 · 보고서 · 종료 코드 (`verify`, §6-3) | 1일 |
| 7 | 시험 (§9-1) | 2일 |
| 8 | 사용 설명서(설치 · PC 설정 · 스케줄러 등록 예시) | 0.5일 |
| | **합계** | **약 14일** |

### 9-1. 시험

| # | 시험 | 통과 기준 |
|---|---|---|
| T1 | 결정성: 같은 DB 를 두 번 export | 파일이 바이트 단위로 같음 (diff 0) |
| T2 | 왕복: export → 빈 시험 스키마에 `restore --full` → 그 스키마를 다시 export | 스키마 이름만 빼고 T1 과 같음 |
| T3 | 최소 diff: 시험 스키마에서 행 1개 수정·추가, 칸 1개 추가 | git diff 가 그 줄들만 |
| T4 | 증분: 판 3 실측 차이(1434 → 23302 복사본) 재현 | `plan` 결과가 §6-1 실측 예와 같고, `apply` 뒤 `verify` 종료 코드 0 또는 1(규칙상 차이만) |
| T5 | 되돌리기 | rollback 실행 뒤 적용 전과 같음 |
| T6 | 안전장치: 1433 지정, `role` 없는 DB 에 apply, 원본 연결로 UPDATE | 모두 거부 |
| T7 | 민감 칸 | `omit` 칸 값이 저장소 어디에도 없음 (저장소 전체 grep) |
| T8 | 리터럴 | NULL·`'`·줄바꿈·한글·이모지·datetime2(7)·float·varbinary 왕복 일치 |
| T9 | 성능 | 1434 `backup` 전체 시간, 증분 `plan` 시간, 저장소 크기 기록 |
| T10 | 검증이 잡아내는가: 시험 스키마에서 ① 행 1개 삭제 ② 프로시저 본문의 조건 1개 변경(줄 수 같음) ③ 함수 1개 삭제 ④ `keep_rows` 대상 행 변경 ⑤ export 중 다른 연결로 행 추가 | ①②③ 은 종료 코드 2 와 해당 항목 표시(②는 줄 수 같고 해시 다름으로 표시) · ④ 는 「규칙상 차이」로 종료 코드 1 · ⑤ 는 재읽기 후 일치하거나 「변동」 표시 |
| T11 | 미분류 처리(§5): 시험 스키마에 ① `password` 칸이 있는 작은 새 표 ② 6만 행 새 표 ③ 기존 분류 표에 `api_key` 칸 추가 | ① 구조+데이터, `password` 값 없음 ② 구조만 ③ 그 칸만 빠짐 · 셋 다 경고와 종료 코드 1 |
| T12 | 다른 DB 등록·동기화(§5-1): ① 다른 PC 의 SQL Server(예: 개발 PC 로컬, 기본 정렬이 다른 것)를 `db add` ② 그 PC 설정 `dbs:` 로 주소만 바꿔 접속 ③ `db add --schema HMP_T` 로 등록한 빈 대상에 `restore --full --target-schema HMP_T` ④ 원본 판보다 낮거나 권한이 모자란 대상에 `plan` | ① 정체·판·정렬·권한 표시, `role: [source]` 로 생성 ② 정체 확인 통과 · 주소를 틀리면 멈춤 ③ V2 종료 코드 0, 칸 정렬이 원본과 같음 ④ 무엇이 안 맞는지 알리고 멈춤 |

시험 대상은 23302 서버에 만든 시험용 스키마(예: `HMP_T`)나 시험 DB 를 쓴다. hmp 계정에 CREATE SCHEMA 권한이 있는지는 0단계에서 확인한다(§10 결정 7).

---

## 10. 결정할 것 (사용자)

| # | 질문 | 제안 |
|---|---|---|
| 1 | **민감 데이터를 git 에 어떻게 둘까** (§3-3) | 비밀값·인증 정보 칸은 `omit`. 개인정보 표(`partner`·`partner_bank_account`·`partner_rrno_archive`·`business_place` 등)는 데이터를 넣되 저장소를 비공개로 하고 접근자 제한. 또는 `data: none` |
| 2 | 로그·시험 데이터(7GB)와 재해 대비 | git 에는 구조만. 로그 데이터가 필요하면 .bak 을 별도 주기로 병행 |
| 3 | 시점 일관성 | 그 DB 에 쓰기가 적은 때 export. 정확한 시점이 필요하면 DB 관리자에게 `ALLOW_SNAPSHOT_ISOLATION ON` 요청 |
| 4 | 저장소 위치와 두 번째 사본 | **위치는 결정됨(2026-12-09)**: 고정하지 않는다. 로컬 경로와 원격은 PC 마다 설정한다(§8-1). 남은 것은 원격 하나(예: Gitea 비공개)에 더해 다른 서버의 원격을 하나 더 둘지다 |
| 5 | 어느 DB 를 쓰기 대상(`role: target`)으로 열까 | 처음에는 23302 만 target. 1434 는 source 만 |
| 6 | 주기와 시각 | **결정됨(2026-12-09)**: 고정하지 않는다. 도구에는 스케줄이 없고, 실행하는 PC 가 수동 실행이나 스케줄러 등록으로 정한다(§8) |
| 7 | 시험 장소 | 23302 서버의 시험용 스키마 또는 시험 DB |
| 8 | 도구 소스 위치 | **결정됨(2026-12-09)**: `…\works\2026\202612\20261209\dev` (§8-1). export·import 경로와 git 저장소는 고정하지 않음 |
| 9 | 새로 생긴 미분류 표의 기본 처리 (§5) | **결정됨(2026-12-09)**: 구조+데이터, 단 5만 행 초과는 구조만. 민감 이름 칸은 자동 omit. 경고를 보고 사람이 `types_file` 에 등록 |

---

## 11. 위험과 대응

| 위험 | 영향 | 대응 |
|---|---|---|
| 민감 데이터가 git 이력에 남음 | 저장소 접근자에게 비밀값·개인정보 노출. 이력에서 지우기 어려움 | §3-3 규칙 · 첫 push 전에 T7 통과 필수 · 비공개 저장소 |
| 저장소 비대 | push·clone 이 느려짐 | 로그·백업 표 제외 · 해시 버킷 · 결정적 출력 · 크기를 매 commit 기록(T9) |
| 출력이 결정적이지 않음 | 바뀐 게 없어도 diff 가 생겨 이력이 쓸모없어짐 | T1 을 매 판 시험 · 정렬·형식 고정 · 자동 생성 이름 정규화 |
| export 중 쓰기 | 테이블 사이 시점 어긋남 | 쓰기가 적은 때 실행 · V1 재읽기·「변동」 표시 · 스냅샷 격리(결정 3) |
| 여러 PC 가 같은 별칭을 동시에 backup | push 충돌, 이력 꼬임 | commit 전 원격 확인 · 더 최신 commit 이 있으면 멈춤 (§8) |
| DDL 생성 누락 · 데이터 빠짐 | 복원한 구조·데이터가 원본과 다름 | export 직후 V1 · import 뒤 V2 (§6-3) · T2 왕복 · T10 |
| 서버마다 달라야 하는 행을 덮음 (예: `datasource` local 행) | 그 DB 를 쓰는 앱이 잘못 연결됨 | `keep_rows` 지정 · 첫 diff 보고서가 후보를 모아 보여 줌 · DELETE 는 기본 보고만 |
| 다른 DB 를 대상으로 착각 (1433 ↔ 1434) | 엉뚱한 DB 를 덮음 | `expect_server` 확인 · `role: target` 제한 |
| 따로 쌓여 온 DB 와 처음 동기화 | 키가 같은 대상 행이 원본 값으로 덮임 | 먼저 대상 `backup` · `diff` 보고서로 `keep_rows` 결정 · 대상에만 있는 행·객체는 보고만 (§5-1) |
| 판·정렬·권한이 다른 대상 | 적용 중간 실패, 정렬 충돌 | `plan`·`restore` 직전 호환성 검사 · 칸 정렬 명시 · 객체 단위 트랜잭션 (§5-1) |
| `restore --full` 이 export 하지 않은 대상 데이터를 지움 | 구조만 표 데이터·omit 칸 값·keep_rows 행 손실 | 다시 만들 객체만 DROP · `_hmpdb_hold_` 표에 보관 후 되돌림 · 실패하면 보관 표를 남김 · 쓰기 전 대상 backup (§6-2) |
| 원본 계정의 쓰기 권한 | 도구 결함으로 원본 변경 | export 연결 SELECT 강제 · T6 |
| git 서버와 DB 가 같은 기계 | 기계 장애 때 백업도 함께 잃음 | 로컬 클론 + 결정 4 |
