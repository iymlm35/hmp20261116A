# hmpdb — MSSQL 스키마 스크립트 백업·형상관리 도구

설계: `../HMP_스키마_동기화_계획서.md` · 진행: `TODO.md`

- **export**: 스키마 하나를 결정적인 SQL 스크립트(구조 + 규칙에 따른 데이터)와 `manifest.json` 으로 씁니다. 원본에는 SELECT 만 보냅니다.
- **import**: export 폴더로 대상 스키마를 전체 다시 만듭니다. 트랜잭션 하나로 실행하고, 오류·검증 불일치·중단이 나면 ROLLBACK 합니다.
- **verify**: import 결과를 export 폴더와 비교(V2)만 합니다. 대상에 쓰지 않습니다.

export 와 import 는 서로 독립이며 git 과 관계없습니다. 스키마 이름은 코드에 고정하지 않습니다. 설정의 `db.schema`(또는 `--schema`·`--target-schema`)로만 받습니다.

## 설치

Python 3.14, 패키지 `pymssql`(2.4.2 에서 확인) · `PyYAML`.

```
pip install pymssql PyYAML
```

이 폴더(`dev`)에서 `python -m hmpdb …` 로 실행합니다. 다른 폴더에서 실행할 때는 `PYTHONPATH` 에 이 폴더를 넣습니다.

## 설정 JSON

작업마다 설정 파일 하나를 씁니다. 예시는 `examples/export.example.json` · `examples/import.example.json` 에 있습니다. 모르는 키가 있거나 필수 키가 빠지면 실행하지 않고 멈춥니다. 상대 경로는 설정 파일이 있는 폴더를 기준으로 풉니다.

| 키 | 뜻 |
|---|---|
| `db.host` · `db.port` · `db.database` · `db.schema` · `db.user` | 접속과 대상 스키마 |
| `db.expectServer` | 접속한 서버의 `@@SERVERNAME`. 다르면 멈춤 |
| `secret.provider` | `env`(`secret.ref` = 환경변수 이름) · `prompt`(실행 때 입력) · `json`(`secret.password`, 임시용) |
| `path` | export 폴더. export 는 여기에 쓰고 import·verify 는 여기서 읽음 |
| `rules` | export 규칙 파일(YAML). 예: `examples/HMP.rules.yml` |
| `reportPath` | import·verify 보고서 폴더(없으면 현재 폴더의 `report`) |
| `import.allowWrite` | `true` 여야 import 가 대상에 씀 |
| `import.preExport` | import 전에 대상 스키마를 export 해 둘 기준 폴더(실행마다 새 폴더) |
| `import.keepRows` | 남길 대상 행 `[{"table": …, "where": …}]`(PK 있는 data 표만) |
| `import.dropTargetOnlyObjects` | export 에 없는 대상 고유 객체를 지울지 |

비밀번호는 설정 파일·보고서·화면 어디에도 쓰지 않습니다. 환경변수(`env`)나 실행 때 입력(`prompt`)을 쓰세요.

## 규칙 파일(YAML)

- 표 처리: `table_action` → `types_file`(+`type_action`) → `patterns` → `unclassified`. 처리는 `data`(구조+데이터) · `structure_only`(구조만) · `exclude`(빼기).
- 칸 처리: `omit` → `allow` → `auto_omit_patterns`(비밀값·인증 정보, 자동 omit + 경고).
- `personal_patterns`: 개인정보 칸. 빼지 않고 export 하며, manifest(`v1.personal`)와 보고서의 「개인정보 칸」에 표시만 합니다(경고 아님).
- `columns.hash` 는 지원하지 않습니다(있으면 멈춤).

## 명령

```
python -m hmpdb export --config export.json [--path 폴더] [--schema 스키마]
python -m hmpdb import --config import.json [--path 폴더] [--target-schema 스키마]
python -m hmpdb verify --config import.json [--path 폴더] [--target-schema 스키마]
```

- import 는 시작 전에 대상 DB 이름을 직접 입력받고, source·target 정보와 필요 용량을 담은 확인 메시지를 보여 줍니다. `y` 일 때만 진행합니다.
- 대상 스키마 이름이 원본과 다르면 정의 안의 스키마 이름을 바꿉니다(리터럴·주석 밖 식별자만).
- import 하는 동안 대상 스키마의 표는 트랜잭션에 잠깁니다. 그 DB 를 쓰는 앱을 멈추는 일은 실행 담당자가 합니다.
- 끝나지 않은 import(프로세스 강제 종료 등)는 설정 파일 폴더의 `import_<DB>_<스키마>.running` 표지 파일로 남고, 다음 실행이 알리고 지웁니다. 트랜잭션은 연결이 끊길 때 서버가 되돌립니다.

종료 코드: `0` 정상 · `1` 경고(규칙상 차이 · 자동 omit · 변동 등, 보고서 참고) · `2` 실패(쓰지 않았거나 ROLLBACK 함).

## export 폴더

```
manifest.json          상태(running → ok/failed) · 원본 정보 · 규칙 · 표 처리 · 파일 해시 · V1 결과
schema/                00_schema.sql · types · sequences · tables · foreign_keys · views · functions · procedures · triggers · extended_properties
data/                  표별 INSERT(PK 순 · 5만 행 넘으면 SHA-256 버킷 16개)
state/                 시퀀스·IDENTITY 다음 값
report/                export 보고서(md · json)
```

`.sql` 은 UTF-8(BOM) · CRLF 입니다. manifest 의 상태가 `ok` 이고 V1 이 통과(또는 변동)한 export 만 import 합니다. 파일을 손으로 고치면 해시가 달라 import 가 거부합니다.

## 지원하지 않는 것(만나면 멈춤)

- 표 형식(table type) 사용자 형식 · 전체 텍스트 인덱스 · 다른 스키마의 FK 가 대상 스키마를 가리키는 경우
- 규칙 파일의 `columns.hash`
- 데이터 export 에서 지원하지 않는 칸 형식(보고서에 표·칸 표시)

## 시험

```
python -m pytest tests/test_unit.py            # DB 없이
python -m pytest tests/test_10_safety.py       # 원본 읽기 · 대상에 쓰지 않음
python -m pytest tests/test_20_failures.py     # 대상 import 실패 경로(모두 ROLLBACK)
```

DB 시험은 `tests/conf/*.json` 의 접속 정보와 스키마 이름을 쓰고, 비밀번호는 그 설정이 가리키는 환경변수에서 읽습니다. 시험 hook 은 시험 코드만 넘기며, hook 을 받은 import 는 COMMIT 하지 않습니다.
