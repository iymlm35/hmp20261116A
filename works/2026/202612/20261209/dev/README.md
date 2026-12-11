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
| `secret.provider` | `json`(`secret.password` = 비밀번호 — 비밀 저장소가 정해질 때까지 이것을 씀) · `env`(`secret.ref` = 환경변수 이름) · `prompt`(실행 때 입력) |
| `path` | export 폴더. export 는 여기에 쓰고 import·verify 는 여기서 읽음 |
| `rules` | export 규칙 파일(YAML). 예: `examples/HMP.rules.yml` |
| `reportPath` | import·verify 보고서 폴더(없으면 현재 폴더의 `report`) |
| `import.allowWrite` | `true` 여야 import 가 대상에 씀 |
| `import.preExport` | import 전에 대상 스키마를 export 해 둘 기준 폴더(실행마다 새 폴더) |
| `import.keepRows` | 남길 대상 행 `[{"table": …, "where": …}]`(PK 있는 data 표만) |
| `import.dropTargetOnlyObjects` | export 에 없는 대상 고유 객체를 지울지 |

비밀번호는 비밀 저장소(1Password · Proton Pass · Vaultwarden 등)가 정해질 때까지 설정 JSON 에 적습니다(`"secret": { "provider": "json", "password": "…" }`). 도구는 비밀번호를 보고서·화면·manifest 에 쓰지 않습니다. 설정 파일이 새면 비밀번호도 새므로 아래를 지키세요.

- 설정 파일은 export 폴더·preExport 폴더 밖에 둡니다.
- 설정 파일은 실행하는 Windows 사용자만 읽게 합니다. 상속 권한을 끊고 자기 계정에만 모든 권한(`F`)을 줍니다. `(R,W)` 만 주면 다 쓴 뒤 그 파일을 지울 수 없습니다. 아래는 명령 프롬프트(cmd) 용이고, PowerShell 에서는 `"%USERNAME%:F"` 대신 `"${env:USERNAME}:F"` 로 씁니다(`"$env:USERNAME:F"` 로 쓰면 계정 이름이 빠져 icacls 가 실패합니다).

  ```
  icacls import.json /inheritance:r /grant:r "%USERNAME%:F"
  ```

- 설정 파일을 메일·메신저·저장소로 넘기지 않습니다. 넘길 때는 `secret.password` 를 지운 사본을 넘깁니다.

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
  - 필요 용량은 트랜잭션 하나가 COMMIT 까지 쓰는 양입니다. 데이터 파일은 import 파일 크기의 6배, 로그 파일은 10배로 어림합니다(2026-12-10 실측 5.4배·9.3배를 올림).
  - hmp 계정은 대상 디스크 빈 공간을 볼 수 없어 「확인하지 못함」으로 나옵니다. 대상 서버의 디스크는 실행 담당자가 확인하세요.
- 대상 스키마 이름이 원본과 다르면 정의 안의 스키마 이름을 바꿉니다(리터럴·주석 밖 식별자만).
- import 하는 동안 대상 스키마의 표는 트랜잭션에 잠깁니다. 그 DB 를 쓰는 앱을 멈추는 일은 실행 담당자가 합니다.
- 끝나지 않은 import(프로세스 강제 종료 등)는 설정 파일 폴더의 `import_<DB>_<스키마>.running` 표지 파일로 남고, 다음 실행이 알리고 지웁니다. 트랜잭션은 연결이 끊길 때 서버가 되돌립니다.

실측(2026-12-10, 1434 `ERP` → 23302 `ERPH202611B`, 스키마 하나 · 표 894 · import 파일 697MB):

| 작업 | 시간 |
|---|---|
| export(원본) | 77초 |
| import(확인·preExport 포함 · COMMIT) | 약 24분 |
| import 실패 뒤 ROLLBACK | 약 10분(실패 시점에 따라 다름) |
| verify | 약 30초 |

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

준비: 기준 export 두 개를 먼저 만듭니다(시험이 만들지 않음).

```
python -m hmpdb export --config tests/conf/export_src.json   # 원본 → _run/src_export
python -m hmpdb export --config tests/conf/export_tgt.json   # 대상(import 전) → _run/tgt_before
```

순서는 `test_unit` → `test_10` → `test_20` → `test_30` 입니다. `test_20` 은 끝에 대상을 다시 export 해 `_run/tgt_before` 와 바이트 단위로 같은지 봅니다. `test_30` 은 대상을 바꾸므로, 그 뒤에 `test_20` 을 다시 돌리려면 `_run/tgt_before` 를 지우고 대상 export 를 다시 만드세요.

```
python -m pytest tests/test_unit.py            # DB 없이
python -m pytest tests/test_10_safety.py       # 원본 읽기 · 대상에 쓰지 않음
python -m pytest tests/test_20_failures.py     # 대상 import 실패 경로(모두 ROLLBACK)
python -m pytest tests/test_30_commit.py -s    # 실제 import(COMMIT) · T21 ① · T9 측정
```

- DB 시험은 `tests/conf/*.json` 의 접속 정보 · 스키마 이름 · 비밀번호(`json` 공급자 `secret.password`)를 씁니다. 실제 비밀번호가 들어 있으므로 `tests/conf` 폴더는 시험하는 사용자만 읽고 쓰게 두고(명령 프롬프트 기준 `icacls tests\conf /inheritance:r /grant:r "%USERNAME%:(OI)(CI)F"` · 폴더 안 파일은 `icacls tests\conf\*.json /inheritance:r /grant:r "%USERNAME%:F"`), 이 폴더를 다른 사람에게 넘기거나 공유 폴더에 두지 마세요. 시험이 이 폴더에 만드는 변형 설정(비밀번호 포함)은 시험이 끝나면 지웁니다.
- 시험 hook 은 시험 코드만 넘기며, hook 을 받은 import 는 COMMIT 하지 않습니다.
- `test_30_commit.py` 는 대상 스키마를 실제로 바꿉니다. 환경변수 `HMPDB_T2_COMMIT` 에 `tests/conf/import_tgt.json` 의 대상 DB 이름을 넣었을 때만 돌고, 아니면 건너뜁니다.
- 시험은 `_run/`(export 사본 · preExport · 보고서)에 씁니다. 개인정보 칸이 들어 있으니 시험이 끝나면 `_run/` 을 지우세요.
