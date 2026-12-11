# MSSQL 스키마 스크립트 백업·형상관리 도구(hmpdb) — 결과 보고서

- 작성일: 2026-12-10(12/11 보탬: §5 #5 · §6-1 비밀값 누출 · 시험 설정 `json`)
- 근거 문서: [HMP_스키마_동기화_계획서.md](HMP_스키마_동기화_계획서.md)(판 6) · 진행 기록 [dev/TODO.md](dev/TODO.md) · 사용 설명 [dev/README.md](dev/README.md)
- 대상: source `192.168.1.170:1434` / `ERP`(읽기 전용) · target `192.168.1.21:23302` / `ERPH202611B`(12/10 `ERPH202611A` 에서 바꿈) · 스키마 `HMP` · 계정 `hmp`

## 1. 요약

- 계획서 판 6 의 도구를 `dev` 폴더에 만들었다. 명령은 export · import · verify 세 가지다. 구성은 Python 3.14 + pymssql + PyYAML 이고, 소스 17개 파일 3,189줄이다.
- 계획서 §9-1 시험을 모두 통과했다. 단위 13개(12/11 `test_secret_json_provider` 추가), DB 시험 32개다.
  - 마지막 코드로 전체를 다시 돌렸다(12/10 17:14~17:41 · 27분): 37개 통과(단위 12 · test_10 11 · test_20 14). test_30 7개는 `HMPDB_T2_COMMIT` 이 없어 건너뛰었다. COMMIT 이 다시 일어나지 않게 막는 실행 조건이 동작한 것이다.
  - 실행이 시작되고 6초 뒤에 `importer.py` 주석 한 줄(로그 배수 9.4 → 9.3)을 고쳤다. 동작은 바뀌지 않았다. 그래서 test_20 안에서 함수를 직접 부른 시험은 그 주석만 다른 판으로 돌았다.
  - 그 뒤(12/11) T7 을 고치고 허용 목록을 정해 단위 12 · test_10 11 을 다시 돌렸다. 모두 통과했다. test_20 · test_30 과 도구 소스는 그 뒤로 바뀌지 않았다.
  - 시험 설정을 `json` 공급자로 바꾼 뒤(12/11 · §6) 환경변수 없이 기준 export 2개를 다시 만들고 단위 13(`test_secret_json_provider` 추가) · test_10 11 · test_20 14 를 다시 돌렸다. 모두 통과했다(test_20 은 28분 · 끝에 대상이 기준 export 와 같음). test_30 은 대상을 다시 바꾸므로 돌리지 않았다.
  - 대상에 쓰지 않는 시험(test_10): 11개. 원본을 읽거나, 대상에 접속한 뒤 쓰기 전에 멈춘다.
  - import 실패 경로(test_20): 14개.
    - 8개는 BEGIN 뒤 실패해 ROLLBACK 했다. 그중 T5 ② 는 프로세스를 죽여 서버가 되돌렸다.
    - 6개는 BEGIN 전에 멈추거나(4), export 경고·대상 비교만 한다(2).
    - 매 시험 뒤 대상 지문(객체 정의 시각 · 표별 행 수 · 시퀀스 값 · 확장 속성 수)이 같았다. 끝에 대상을 다시 export 하니 시험 전 기준과 바이트 단위로 같았다.
  - 실제 import(test_30): 7개. COMMIT 은 1회이고, T21 ①·T9 를 함께 잰다.
- 실제 import(T2)를 1회 COMMIT 했다. 그래서 `ERPH202611B` 의 `HMP` 는 지금 1434 `ERP` 의 `HMP`(12/10 13:15 export)와 같은 구조·데이터다. 다른 것은 규칙상 차이 231건이다.
  - exclude 표 173.
  - 행 있는 structure_only 표 45.
  - 원본보다 큰 시퀀스 다음 값 8.
  - 되돌린 omit 칸 값 5.
- 시험하면서 결함 5건을 찾아 고쳤다(§5). 그 가운데 1건은 T9 실측으로 드러난 용량 어림 오류다. import 확인 메시지가 필요 용량을 실제의 1/5~1/9 로 보였다.
- **export 파일에 비밀값이 평문으로 들어 있다(§6-1).** 원본 `HMP.ai_column_value.values_json`(AI 칸 분석 데이터)이 DB 비밀번호 · 비밀번호 해시 · API 키 · 토큰 값을 담고 있기 때문이다. 사용자 결정(12/11)으로 그대로 export 한다. export·preExport 폴더 접근 제한은 실행 담당자가 한다.
- 스키마 이름은 코드·시험에 넣지 않았다. 설정 JSON(`db.schema`)과 파라미터로만 받는다.

## 2. 만든 것

| 위치 | 내용 |
|---|---|
| `dev/hmpdb/` | 도구 소스. config · secrets · conn · catalog · ddl · data · rules · sqltext · util · exporter · importer · verify · report · hooks · cli · `__init__` · `__main__` |
| `dev/examples/` | 규칙 파일 `HMP.rules.yml` · 표 유형 `HMP.table_types.csv`(분류 문서 CSV 에서 만듦) · 설정 예시 2개 |
| `dev/tests/` | 단위 시험 · DB 시험 3개 파일 · 시험 설정 `tests/conf/*.json`(접속·스키마 이름은 여기에만) |
| `dev/README.md` | 설치 · 설정 키 · 규칙 파일 · 명령 · export 폴더 구성 · 실측 시간 · 시험 준비·순서 |

명령:

```
python -m hmpdb export --config export.json [--path 폴더] [--schema 스키마]
python -m hmpdb import --config import.json [--path 폴더] [--target-schema 스키마]
python -m hmpdb verify --config import.json [--path 폴더] [--target-schema 스키마]
```

계획서대로 들어간 주요 기능:
- **export**
  - 원본에는 SELECT 만 보낸다.
  - 출력은 결정적이다. 칸은 원본 순서, 객체는 이름순이다. `.sql` 은 UTF-8 BOM · CRLF 로 쓰고 JSON 은 BOM 없이 쓴다. 데이터는 PK 순으로 쓴다(PK 없는 표는 계산 칸을 뺀 모든 칸 순). PK 있고 5만 행이 넘는 표는 SHA-256 버킷 16개로 나눈다.
  - manifest 에 파일 해시를 적고, V1 을 검사한다(건수 · 객체 수 · 모듈 해시 · 민감 칸 · NOT NULL 민감 칸 경고).
  - 개인정보 칸은 표시만 하고 export 한다.
- **import 전 확인**
  - 대상 DB 이름을 직접 입력받는다.
  - 확인 메시지에 source · import 폴더 · target · preExport · 용량을 보여 주고, `y` 일 때만 진행한다.
  - preExport 는 실행마다 새 폴더에 쓰고, import 할 export 의 manifest 처리를 규칙으로 쓴다.
- **import 실행**
  - 트랜잭션 하나로 ① 보관부터 ⑨ V2 까지 하고 COMMIT 한다. 오류 · V2 불일치 · 예외 · 연결 끊김이 나면 ROLLBACK 한다.
  - invalid 항목은 저장점으로 최대 5회 다시 시도한다.
  - 권한 부족 · 공간 부족 오류는 다시 시도하지 않는다. 표시하고 종료한다.
  - 진행 중 표지 파일을 남긴다.
- **verify**: V2 만 하고, 규칙상 차이를 import 와 같은 기준으로 센다.
- **시험 hook**: ①~⑤ 는 시험 코드가 함수에 넘길 때만 켜진다. hook 을 받은 import 는 늘 ROLLBACK 한다.

## 3. 시험 결과

모든 쓰기 시험은 `ERPH202611B` 의 `HMP` 에만 했다. 1434 `ERP` 연결은 읽기 전용이다. SELECT 가 아닌 문장은 보내기 전에 거부하고(T6), export 중 원본에 보낸 문장이 모두 SELECT 인지 확인했다(T17 ②).

| 시험 | 내용 | 결과 |
|---|---|---|
| 단위 13 | 스키마 이름 바꾸기 · SELECT 전용 검사 · 리터럴 · 지원 안 하는 형식 · GO 분할·모듈 파일 · 확장 속성 · 규칙 순서·hash 멈춤·개인정보 표시 · V2 규칙 클래스 · `json` 비밀 공급자 | 13/13 통과(12/11) |
| T6 | 1433→1434 오기 · `allowWrite` 없음 · 원본 연결 UPDATE·DELETE | 모두 쓰기 전에 거부 · 원본에 보낸 문장 0 |
| T19 ①~⑤ | ① 모르는 키 ② `expectServer` 없음 ③ 다른 현재 폴더의 상대 경로 ④ PK 없는 표 `keepRows` ⑤ `columns.hash` | 모두 기준대로 멈춤·풀림 |
| T15 | 의존 순서(`v_code` 가 `fn_code` 뒤) | 통과 |
| T7 | omit·자동 omit 칸이 INSERT 칸 목록에 없음 · `data`·`structure_only` 표의 omit 값이 다른 칸(JSON 안 포함)에 있으면 허용 목록 대조 · 개인정보 칸 표시 | 통과(12/11 고친 판 · 허용 목록 13칸 — §6-1) |
| T17 ② | export 중 `sys.dm_os_volume_stats` → 오류 297 | 「권한 부족」 표시 · manifest 실패 · 종료 2 |
| T4 | data 표 목록 가운데 표의 첫 INSERT 를 없는 표로 바꿈(해시 검사 끔) | ④ 오류 208 · 다시 시도 없이 ROLLBACK · 종료 2 · 대상 그대로 |
| T5 ① | V2 직전에 같은 트랜잭션에서 대상 행 하나를 지움 | V2 불일치(그 표의 건수·체크섬 다름) → ROLLBACK · 종료 2 · 대상 그대로 |
| T5 ② | ④ 도중 프로세스 강제 종료 | 서버가 되돌림 · 표지 파일이 남아 다음 실행에서 「끝나지 않은 import」 안내 |
| T16 ① | 확인 메시지에 `n` · 빈 입력 · 표준 입력 없음 | BEGIN 전에 멈춤 · 종료 2 · 표지 파일 없음 |
| T16 ② · T17 ① | ③ 단계 문장 결과를 오류 1105 · 229 · 2760 으로 바꿈 | 다시 시도 없음(시도 1) · 오류 번호·메시지·파일·문장·객체 표시 · ROLLBACK · 종료 2 |
| T18 | 없는 표를 참조하는 뷰 | 다시 시도 5회 뒤 실패(시도 6 · 오류 208) · ROLLBACK · 종료 2 |
| T20 | NOT NULL 민감 칸 표를 `data` 로 되돌린 규칙 | export 경고 3표 · import ④ 오류 515 → ROLLBACK · 종료 2 |
| T21 ② | T20 export 를 preExport 를 둔 설정으로 import | preExport 실패(NOT NULL 민감 칸) · BEGIN 전에 멈춤 · 그 폴더 import 거부 · 이전 P 폴더 그대로 |
| test_20 끝 | 대상 다시 export ↔ 시험 전 기준 | schema/·data/·state/ 바이트 단위로 같음 |
| **T2** | 1434 export → `ERPH202611B` `HMP` import(preExport · `y`) | V2 불일치 0 · **COMMIT** · 종료 1 · 규칙상 차이 231 |
| T2 verify | import 직후 `verify` | 같은 종류별 건수 · 종료 1 |
| T2 그대로 둔 것 | structure_only · exclude · 대상 고유 표의 행(남긴 칸의 체크섬 — text·xml·timestamp 등 체크섬 못 내는 형식 제외) · exclude · 대상 고유 표의 정의(칸·인덱스·CHECK·FK) · PK 맞는 행의 omit 값 | import 전과 같음(구조가 다른 structure_only 10표는 계획대로 다시 만들어 정의가 바뀜 · 행은 같음) |
| T2 모듈·속성·칸 | 모듈 SET 옵션 · 확장 속성 202(표 8 · 칸 194) · 칸 순서 | 원본과 같음 · 오류 111 없음 |
| T2 다시 export | 대상 다시 export ↔ 1434 export | schema/·data/ 바이트 단위로 같음 · 다음 값은 원본 이상이고 import 전 대상 이상 · 그대로 둔 표의 IDENTITY 는 import 전 그대로 |
| T21 ① | preExport 폴더 | 새 폴더 `ERPH202611B_HMP_20261210-162336` · 경로가 화면·보고서에 나옴 · manifest 처리대로(omit 칸 없음) · 「되돌려지지 않는 것」 목록 |
| T9 | 측정 | §4 |

V2 객체 수(T2·verify): 원본과 대상 모두 아래와 같다.
- 표 773 · 칸 17,468 · DEFAULT 1,501 · PK 765 · UQ 64 · CHECK 100 · 인덱스 911 · FK 119
- 확장 속성 202 · 뷰 2 · 스칼라 함수 49 · 인라인 함수 5 · 프로시저 1 · 시퀀스 402

T2 의 import 계획:
- 다시 만들 표 578개. 그중 10개는 구조가 다른 structure_only 표다.
- 그대로 둘 structure_only 표 143개.
- 대상 고유 표 0개.

## 4. 실측(T9 · R-4)

| 항목 | 값 |
|---|---|
| 1434 export | 77초 · export 폴더 697.5MB(import 파일 696.6MB) |
| import(T2 · COMMIT) | 1,454초(약 24분) · 10초 표본 144개 |
| verify | 약 34초 |
| 로그 사용량 | 11.9MB → 최대 6,523.9MB(+6,512MB · import 파일의 9.3배) · COMMIT 직후 3,964.5MB · 약 10분 뒤 약 19MB(SIMPLE) |
| 데이터 사용량 | 7,878.6MB → 최대 11,651.4MB(+3,773MB · 5.4배) · COMMIT 직후 11,651.4MB · 약 10분 뒤 7,822MB(지운 표 공간 해제) |
| 파일 크기 | 데이터 11,848MB · 로그 6,600MB · tempdb 3,664MB — T2 동안 늘지 않음(앞선 dry-run 이 이미 키움) |

COMMIT 직후 값은 T9 의 마지막 표본이다. 약 10분 뒤 값은 16:57 에 다시 돌린 T16 ① 의 확인 메시지(파일 크기 − 빈 공간)에서 구했다. T2 의 COMMIT 은 16:47 쯤이다.

dry-run(R-4 2차, hook 있음 → ROLLBACK)의 단계별 시간은 아래와 같다. 합계는 1,758초(29분)다. 단계가 바뀔 때 찍은 시각으로 쟀고, V2 시작 시각은 남지 않아 ⑧ 과 함께 적었다.

| 단계 | 시간 | 비고 |
|---|---|---|
| 확인·preExport | 90초 | |
| ① 보관 | 345초 | 구조 다른 structure_only 10표 복사 |
| ② 떼기·DROP | 17초 | |
| ③ schema | 11초 | |
| ④ data | 285초 | |
| ⑤ 되돌림 | 397초 | |
| ⑥⑦ | 약 3초 | |
| ⑧ · V2 | 약 23초 | |
| ROLLBACK | 586초 | |

- hmp 계정으로 볼 수 없는 것이 두 가지다.
  - 대상 디스크 빈 공간: 확인 메시지에 「확인하지 못함(권한 없음)」으로 나온다.
  - tempdb 사용량: 파일 크기만 볼 수 있다.
- **용량 어림을 고쳤다.** 확인 메시지는 데이터·로그 각각 import 파일 크기의 1배로 어림했다.
  - T2 에서는 그 어림으로 「늘어나야 할 양 0.0MB」를 보였다. 실제로는 데이터 3,773MB · 로그 6,512MB 를 썼다.
  - 앞선 dry-run 이 키워 둔 빈 공간(데이터 3,969MB · 로그 6,588MB) 안에 들어가서 파일이 늘지 않았다. 빈 공간이 모자랐다면 파일 자동 증가에 기대야 했는데, 디스크 여유는 hmp 계정으로 확인할 수 없다.
  - 어림을 데이터 6배 · 로그 10배(실측을 올림)로 고치고, 두 줄에 필요량을 보이게 했다.
  - 고친 메시지: 「데이터 파일: … · 필요 4,179.5MB(import 파일 크기 × 6)」 「로그 파일: … · 필요 6,965.8MB(… × 10)」.
  - 실행 담당자는 대상 서버 디스크에 이만큼의 여유가 있는지 확인해야 한다. ROLLBACK 해도 늘어난 파일은 줄지 않는다.

## 5. 찾아서 고친 결함

설계 단계(판 6 교차 검토)에서 고친 것은 계획서의 판 이력에 있다. 예를 들면 아래와 같다.
- 시퀀스 DROP 순서: 오류 3729.
- 모듈 SET 과 CREATE 를 한 배치로 보냄: 오류 111.
- `RESTART WITH` 가 `start_value` 를 바꿈.
- 꺼진 FK 45개를 켜서 붙임.

여기에는 구현·시험에서 고친 것만 적는다.

| # | 결함 | 드러난 곳 | 고친 것 |
|---|---|---|---|
| 1 | V2·`verify` 가 쓰는 `verify._ManifestRules` 에 `personal()` 이 없어 ⑨ V2 에서 `AttributeError` → 모든 import 가 ROLLBACK(종료 2) | R-4 dry-run 1차 | manifest `columns_rules.personal_patterns` 로 판정하는 `personal()` 추가 · 단위 시험 `test_manifest_rules_has_every_rules_method`(export 의 `build_files` 가 규칙 객체에 부르는 메서드를 V2 클래스가 모두 가짐 — `build_files` 소스에서 목록을 읽어 비교) |
| 2 | 시험 hook ② 가 오류의 「문장」으로 실행한 문장 대신 파일 이름을 보고 | test_20 교차 검토 | `_hook_error` 가 마지막으로 실행한 문장을 받음 · T16 ②/T17 ① 이 화면·보고서의 문장을 확인 |
| 3 | import 확인 메시지의 필요 용량 어림이 실제의 1/5~1/9 | T9 | `DATA_FACTOR` 6 · `LOG_FACTOR` 10 · 두 줄에 필요량 표시 · 계획서 §6-2 · T16 ① 확인 항목 추가 |
| 4 | 시험 세 곳(test_10 T19 ⑤ · test_20 T20 · 단위 시험 1개)이 규칙 파일을 설정이 아니라 파일 이름(`examples/HMP.rules.yml`)으로 엶 | 마지막 점검 | `conftest.rules_text()` · 단위 시험은 `export_src.json` 의 `rules` 경로에서 읽음 · 전체 다시 실행에서 통과 |
| 5 | T7 이 omit 값을 `data` 표에서만, 리터럴 전체가 같을 때만 찾아 `structure_only` 표의 비밀값과 JSON 칸 안의 값을 놓침 | 보고서를 쓰며 비밀번호 누출 검사 | `structure_only` 표의 omit 값도 원본으로 · JSON 값이면 그 안의 문자열까지 비교 → `ai_column_value.values_json` 등 13칸을 찾음 · 단위 12 + test_10 11 다시 통과 |

시험 코드는 실행 전에 따로 교차 검토했다.
- test_20 은 확인된 지적 19건을 반영했다. 예: 확인 메시지 항목 · 실패 원인 · 대상 표시 · 사본 정리.
- test_30 은 확인된 지적 5건을 반영했다. 예: 그대로 둔 표의 IDENTITY · 확장 속성 범위 · 정의 비교 · P 파일 검사.

## 6. 시험하지 않은 것과 한계

계획서 §9-1 「시험하지 않음」(사용자 선택 3번 — 시험 스키마 없음 · COMMIT 은 1회):
- 최소 diff.
- 리터럴 경계값과, 표에 없는 형식 칸에서 export 가 멈추는지. 이 둘은 단위 시험만 했다.
- V2 불일치 중 T5 ① 밖의 것: 값만 바뀐 행 · 본문 변경 · 객체 삭제 · `keepRows` 행 변경 · export 중 변동 · 칸 순서만 다른 표.
- 미분류 표·칸 처리.
- 다른 서버·다른 이름의 스키마로 import. 스키마 이름 바꾸기는 단위 시험만 했다.
- 판·정렬이 다르거나 권한이 모자란 대상. 판·정렬 검사로 멈추는 것도 시험하지 않았다.
- `keepRows` 행 보존과 IDENTITY 칸 표의 보관 행 id.
- invalid 가 다시 시도에서 성공하는 경우.
- preExport 로 되돌리기.
- 대상 스키마가 없을 때 만들기. hmp 계정에 CREATE SCHEMA 권한이 없다.

그 밖의 한계:
- 용량 배수(6·10)는 T2 한 번의 실측이다. 표 구성이 크게 다른 스키마나, 그대로 두는 표가 적은 import 에서는 다를 수 있다.
- SQL Server 2022(판 16)만 지원한다. 판·정렬이 다르면 멈추도록 만들었다(결정 12 · 시험하지 않음).
- 비밀번호는 비밀 저장소(1Password · Proton Pass · Vaultwarden 등)가 확정될 때까지 설정 JSON 의 `secret.password`(`json` 공급자)로 받는다(12/11 사용자 · 결정 10 · 저장소는 미정). 설정 파일이 새면 비밀번호도 새므로 README 대로 export 폴더 밖에 두고 그 사용자만 읽게 한다. `env`·`prompt` 도 쓸 수 있다. 시험 설정(`tests/conf`)도 `json` 을 쓴다(12/11 사용자). 그래서 `tests/conf` 는 시험하는 사용자만 읽고 쓰게 권한을 막았고, 시험이 거기에 만드는 변형 설정은 시험이 끝나면 지운다.
- import 시간(약 24분) 동안 대상 스키마의 표가 잠긴다. 그 DB 를 쓰는 앱을 멈추는 일은 실행 담당자가 한다.

## 6-1. export 파일 안의 비밀값 (12/11)

정리하기 전에 비밀번호가 어디에 남았는지 검사했다. 값은 출력하지 않고, 들어 있는지만 봤다.
- 문서 · 메모리 · 소스 · 임시 파일에는 없었다(시험 설정을 `json` 으로 바꾸기 전 검사). 바꾼 뒤에는 사용자 지시대로 `tests/conf` 의 시험 설정 3개(export_src · export_tgt · import_tgt)에 있다(§6 · 시험하는 사용자만 읽고 쓰게 막음). 도구 밖의 erp-h `datasource.yml` 기본값과 Claude Code 대화 기록에도 원래부터 있다(손대지 않음).
- export 데이터 파일 6개에 있었다. 1434 export · 대상 export · preExport 의 `data/ai_column_value.sql` 이다.

원인은 원본 데이터다. 1434 `HMP.ai_column_value`(AI 칸 분석 데이터)는 칸마다 값 표본을 `values_json` 에 담는다. 그런데 비밀값 칸도 분석해서, 그 실제 값이 여기에 들어 있다. 도구는 비밀값 칸 자체는 규칙대로 omit 하지만, 다른 표에 복사된 값은 거르지 못한다.

고친 T7 이 찾은 것(건수 = 값이 들어 있는 리터럴 수):
- `ai_column_value.values_json` 에 든 비밀값 칸: `datasource.db_password` 1 · `hmp_user.password_hash` 20 · `password_history.password_hash` 13 · `msg_channel.api_key` 2 · `test_run.run_token` 22 · `test_created_row.token` 72 · `external_api_key.api_key_id` 36
- 비밀값이 아니라 값이 같은 칸: 이름 패턴으로 자동 omit 된 `external_api_key.api_key_id`·`test_created_row.token` 의 값이 사용자 ID · 부서·조직 코드 · 시험 데이터 칸 12개에 있다.

사용자 결정(12/11):
- `ai_column_value` 는 지금처럼 `data` 로 export 한다(「그대로 둠(허용 목록에 추가)」). `values_json` 을 T7 허용 목록에 넣었다.
- 그래서 **export 폴더와 preExport 폴더에는 DB 비밀번호 · 비밀번호 해시 · API 키가 평문으로 들어 있다.** 폴더 접근 제한은 계획서 §3-3 대로 실행 담당자가 한다.
- ID · 코드 · 시험 데이터 칸 12개도 허용 목록에 넣었다(「허용 목록에 넣음」). 허용 목록은 `tests/conf/t7_allowed.json` 이다.
- 참고: 원본의 이 행을 지우거나, AI 분석이 비밀값 칸을 표본으로 담지 않게 하는 것은 도구 밖의 일이다. 1434 는 이 도구에 읽기 전용이다.

## 7. 정리

- 시험 작업 폴더 `dev/_run` 을 모두 지웠다. 들어 있던 것은 export 사본 · preExport 폴더 · 다시 export 한 폴더 · 시험 보고서다(개인정보 칸 포함). 이 보고서의 숫자는 그 보고서들과 dry-run 로그 · pytest 로그에서 옮겼다. 원본 파일은 정리 때 지웠고, 수치는 [dev/TODO.md](dev/TODO.md) 에도 남겼다.
- 시험이 만든 변형 설정·규칙 파일은 시험이 끝나며 스스로 지웠다. `tests/conf` 에는 설정 3개와 T7 허용 목록만 남았다.
- 임시 스크립트 · 로그 · 비밀번호 실행기를 지웠다. 비밀번호는 문서·로그·보고서 어디에도 쓰지 않았다.
- 진행 중 표지 파일과 남은 프로세스는 없다.
- 12/11 `json` 전환 뒤 다시 돌린 시험의 `_run` · 캐시 · 임시 스크립트도 지웠다. 시험이 `tests/conf` 에 만든 변형 설정은 남지 않았다.
- T2 뒤 다시 돌린 test_20 은 기준(`_run/tgt_before`)을 T2 뒤 대상으로 다시 만든 다음 돌렸다. 대상이 원본과 같아져 ① 보관이 구조 다른 표를 복사하지 않으므로 처음보다 빨랐다. 처음 test_10+test_20 은 2시간 6분(T5 ① 2,380초 · T18 1,840초)이었고, 12/10 마지막 전체는 27분(T5 ① 458초 · T18 430초 · test_20 나머지 각 100초 아래)이었다. 12/11 시험 설정을 `json` 으로 바꾼 뒤 다시 돌린 test_20 전체는 28분이었다(§1).
- `ERPH202611B` 의 `HMP` 는 T2 로 import 한 상태 그대로 둔다. 시험 대상이었고, 계획서가 정한 COMMIT 1회의 결과다. `ERPH202611A` 에는 12/10 재개 뒤 아무것도 쓰지 않았다.
