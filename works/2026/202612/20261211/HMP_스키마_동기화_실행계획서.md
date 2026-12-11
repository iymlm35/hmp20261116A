# HMP 스키마 동기화 실행계획서 — 1434 `ERP` → 23302 `ERPH202611B`

- 작성일: 2026-12-11 (같은 날 교차 검토 반영)
- 실행 결과: 2026-12-11 제안대로 실행 · COMMIT — [실행보고서](HMP_스키마_동기화_실행보고서.md)
- 읽는 사람: 실행 담당자(이 동기화를 실행·승인하는 사람) · DBA
- 쓰는 프로그램: hmpdb — [README](../20261209/dev/README.md) · 설계 [HMP_스키마_동기화_계획서.md](../20261209/HMP_스키마_동기화_계획서.md)(판 6) · 시험 결과 [HMP_스키마_동기화_결과보고서.md](../20261209/HMP_스키마_동기화_결과보고서.md)

## 0. 한 줄 요약

1434 `ERP` 의 `HMP` 스키마를 export 하고(읽기만), 그 결과로 23302 `ERPH202611B` 의 `HMP` 스키마를 트랜잭션 하나로 다시 만든다. 실패하면 ROLLBACK 되어 대상은 그대로 남는다.

- 작업 전체는 약 50분이다.
- 대상 `HMP` 표는 S2 의 트랜잭션(BEGIN ~ COMMIT) 동안만 잠긴다. 성공하면 약 23분이다. 실패하면 ROLLBACK 이 끝날 때까지 잠겨 최대 약 35분이다.

## 1. 대상

| 구분 | 서버 | DB | 스키마 | 계정 | 서버 이름(`@@SERVERNAME`) | 이번 작업에서 |
|---|---|---|---|---|---|---|
| source | `192.168.1.170:1434` | `ERP` | `HMP` | hmp | `sql-h` | **읽기만**. export 연결은 SELECT 만 보낸다. 설정에 `import.allowWrite` 가 없어 import 대상으로도 쓸 수 없다 |
| target | `192.168.1.21:23302` | `ERPH202611B` | `HMP` | hmp | `VPC033\MSSQL2022DEV` | 스키마 전체를 다시 만든다(규칙상 남기는 것은 남김, §4) |

- `ERPH202611A` 에는 쓰지 않는다.
- 두 DB 모두 SQL Server 2022(판 16)이고 정렬은 `SQL_Latin1_General_CP1_CI_AS` 다.
  - 1434 `ERP` 는 2026-12-09 에 쟀다.
  - `ERPH202611B` 는 2026-12-10 에 판 16 · 정렬 · 호환성 160 을 확인했다.
  - 판이 16 이 아니거나 서버·tempdb·DB 정렬이 원본과 다르면 import 가 쓰기 전에 멈춘다. 이 멈춤은 시험하지 않았다.
- 복구 모델은 도구가 검사하지 않는다.
  - `ERPH202611B` 는 2026-12-10 T2 때 SIMPLE 로 보였다(COMMIT 약 10분 뒤 로그가 약 19MB 로 줄었음).
  - S0 에서 다시 확인한다. FULL 이면 COMMIT 뒤에도 로그(약 7GB)가 로그 백업 전까지 비워지지 않는다.

## 2. 지금 상태 (2026-12-11 실측)

- target `HMP` 는 2026-12-10 시험(T2)에서 그때의 1434 export 를 COMMIT 한 상태다. 이번 동기화는 그 뒤 1434 에서 바뀐 것을 반영한다.
- target 사전 점검(hmp 계정 · 읽기 전용 · 09시 대):
  - 60초 동안 행 수가 바뀐 표는 0개였다. 표 946개 · 약 395만 행.
  - 다른 세션 수는 확인하지 못했다. hmp 에는 서버 상태 보기 권한이 없어, 세션 조회를 하면 자기 세션만 보인다. 그래서 「쓰는 앱 없음」은 S0 에서 DBA 가 확인할 때까지 미확인이다.
- 첫 실행 시도에서 1434 export 를 중간에 멈췄다(사용자 중단).
  - `export\sqlh-1434-ERP-HMP` 에 보고서 없는 파일이 남아 있다. 이 폴더는 import 하지 않는다.
  - S1 의 export 가 끝나면 같은 폴더에서 이번에 쓰지 않은 이전 파일을 지운다.
  - 원본에는 SELECT 만 보냈고, target 에는 아무것도 쓰지 않았다.

## 3. 실행 전에 정할 것

아래 「제안」은 2026-12-10 시험(T2)에서 COMMIT 까지 통과한 설정과 같다. 단, 비밀 공급자는 다르다. T2 는 `env` 였고 이번은 `json` 이다. `json` 으로는 ROLLBACK 시험만 했고 COMMIT 은 이번이 처음이다. 제안과 다르게 정하면 그 부분은 시험하지 않은 설정이 된다.

| # | 정할 것 | 제안 | 누가 |
|---|---|---|---|
| D1 | 실행 시각 | 대상 `ERPH202611B` 를 쓰는 앱이 없는 때. 대상 `HMP` 표가 약 23분(실패하면 최대 약 35분) 잠기므로 35분을 기준으로 잡는다 | 실행 담당자 · 세션 확인은 DBA(S0-2) |
| D2 | 산출물 위치 | `d:\root\docs\DEV\vsc_workspaces\hmp202061112-herp\hmpdb-sync\20261211\`. 설정 3개가 이미 여기 있다. 이 아래에 `export\` · `pre\` · `reports\` · `after\` 가 생긴다 | 실행 담당자 |
| D3 | 규칙 파일 | `20261209\dev\examples\HMP.rules.yml`(+ `HMP.table_types.csv`)을 그대로 쓴다. `datasource` · `password_history` · `external_api_key` 는 `structure_only`(대상 행 유지)다. `ai_column_value` 는 비밀값이 든 채로 `data` 다(2026-12-11 사용자 결정) | 실행 담당자 |
| D4 | `import.preExport` | 둔다: `hmpdb-sync\20261211\pre\`. import 직전 대상을 export 해 둔다. 완전 복원 수단은 아니다(§7) | 실행 담당자 |
| D5 | `import.keepRows` | 없음 `[]`. 서버마다 다른 행이 있는 표는 D3 에서 `structure_only` 라 대상 행이 그대로 남는다 | 실행 담당자 |
| D6 | `import.dropTargetOnlyObjects` | `false`. 원본에 없는 대상 고유 객체는 지우지 않고 보고만 한다 | 실행 담당자 |
| D7 | 대상 서버 디스크 여유 | 데이터 파일 쪽 약 4.2GB · 로그 파일 쪽 약 7.0GB(import 파일 697MB × 6 · × 10 어림). tempdb 쪽 약 4GB(① 보관이 임시 표에 복사, 2026-12-10 dry-run 에서 tempdb 3,664MB). hmp 계정은 디스크 빈 공간과 tempdb 사용량을 볼 수 없다. S1 뒤 실제 import 파일 크기로 다시 계산한다(S1-5) | DBA |
| D8 | import 확인 입력(대상 DB 이름 · `y`) | 실행 담당자가 직접 입력한다. Claude 가 대신하라고 지시하면 §5 「Claude 가 실행할 때」 절차를 따른다 | 실행 담당자 |
| D9 | 객체 권한(GRANT·DENY) | 도구는 권한을 다루지 않는다. 다시 만든 표·모듈의 권한은 없어지고 preExport 로도 돌아오지 않는다. S0-4 에서 import 전 권한을 기록하고, 끝난 뒤 DBA 가 비교해 다시 준다 | DBA |
| D10 | DB 백업(BACKUP DATABASE) | 완전 복원이 필요하면 S2 전에 DBA 가 `ERPH202611B` 를 백업한다. preExport 로는 완전히 돌아가지 않는다(§7) | DBA · 실행 담당자 |

## 4. import 가 대상에 하는 일 (요약)

설계 §6-1 대로다.

| 대상에 있는 것 | 처리 |
|---|---|
| `data` 표 | 다시 만들고 원본 행을 넣는다. 대상에만 있던 행은 없어진다 |
| `data` 표의 `omit` 칸(비밀값 등) | 대상의 지금 값을 PK 로 되돌려 넣는다 |
| `structure_only` 표 | 구조가 원본과 같으면 데이터째 그대로 둔다. 다르면 데이터를 보관했다가 다시 만든 표에 같은 이름의 칸만 되돌린다 |
| `exclude` 표 · 원본에 없는 대상 고유 객체 | 지우지 않는다 |
| 모듈(뷰·함수·프로시저) | `CREATE OR ALTER` 로 바꾼다(권한 유지). 형식이 바뀐 모듈만 지웠다 다시 만든다 |
| 시퀀스 · IDENTITY | 원본 다음 값과 import 전 대상 다음 값 중 큰 값으로 맞춘다 |

전 과정이 트랜잭션 하나다. 끝에 원본과 비교(V2)해서 맞을 때만 COMMIT 한다.

## 5. 실행 순서

모든 명령은 `20261209\dev` 폴더에서 실행한다. 명령 프롬프트(cmd) 기준:

```
cd /d D:\root\docs\DEV\vsc_workspaces\hmp202061112-hmpcoms\hmp20261116A\works\2026\202612\20261209\dev
set J=d:\root\docs\DEV\vsc_workspaces\hmp202061112-herp\hmpdb-sync\20261211
set C=%J%\conf
```

PowerShell 이면 `$J`·`$C` 로 두고 명령의 `%J%`·`%C%` 를 바꿔 쓴다.

**Claude 가 실행할 때** (D8 에서 지시한 경우)
- Claude 의 셸에는 대화형 입력이 없다. import 명령을 그대로 돌리면 대상 DB 이름이 빈 값으로 들어가 「확인 안 됨 — 쓰지 않음」으로 멈춘다. 그래서 답을 표준 입력으로 넘기고, 두 번에 나눠 돌린다.
  1. 확인만: `ERPH202611B` 와 `n` 을 넘긴다. 확인 메시지(필요 용량 등)가 나온 뒤 「진행하지 않음(y 가 아님) — 쓰지 않음」으로 멈춘다. preExport 도 하지 않는다. Claude 는 이 확인 메시지를 실행 담당자에게 보이고 진행 지시를 받는다.
  2. 실행: 지시를 받은 뒤 `ERPH202611B` 와 `y` 를 넘겨 다시 돌린다. 확인 메시지 값이 1 과 같은지 보고서에서 다시 본다.
- 셸 도구는 명령을 최대 10분에 끊는다. S1·S4 export 는 시간 제한을 10분으로 두거나 백그라운드로 돌린다. S2 import(약 25분)는 반드시 백그라운드로 돌린다. 도중에 끊기면 서버가 ROLLBACK 하는 데 약 10분이 더 걸린다.

### S0. 사전 점검 (약 5분 · 쓰지 않음)

1. D1~D10 이 정해졌는지 확인한다.
2. 대상에 쓰는 앱·세션이 없는지 본다.
   - (가) hmp 로 60초 동안 HMP 표 행 수 변화가 0 인지 본다(§2 와 같은 읽기 전용 조회).
   - (나) DBA 가 서버 상태 보기 권한이 있는 계정으로 아래 셋이 모두 0행인지 본다. hmp 로 돌리면 자기 세션만 보여 늘 0 이므로 근거가 아니다.
     - 다른 세션: `SELECT session_id, login_name, host_name, program_name FROM sys.dm_exec_sessions WHERE database_id = DB_ID('ERPH202611B') AND session_id <> @@SPID`
     - 열린 트랜잭션: `SELECT st.session_id FROM sys.dm_tran_session_transactions st JOIN sys.dm_exec_sessions s ON s.session_id = st.session_id WHERE s.database_id = DB_ID('ERPH202611B') AND st.session_id <> @@SPID`
     - 잠금: `SELECT DISTINCT request_session_id FROM sys.dm_tran_locks WHERE resource_database_id = DB_ID('ERPH202611B') AND request_session_id <> @@SPID`
   - 하나라도 있으면 S2 를 시작하지 않는다. 도구에는 잠금 대기 시간 제한이 없어 ① 보관·② DROP 이 끝없이 기다릴 수 있다.
3. 복구 모델: `SELECT recovery_model_desc FROM sys.databases WHERE name = 'ERPH202611B'` 가 `SIMPLE` 인지 본다. FULL 이면 로그 처리를 DBA 와 정한다.
4. 권한 기록(D9): 대상 `HMP` 객체·스키마에 걸린 권한을 `%J%\perm_before_ERPH202611B_HMP.txt` 에 남긴다. 읽기 전용 조회다.
   - `SELECT o.name, o.type_desc, p.permission_name, p.state_desc, USER_NAME(p.grantee_principal_id) FROM sys.database_permissions p JOIN sys.objects o ON o.object_id = p.major_id WHERE p.class = 1 AND o.schema_id = SCHEMA_ID('HMP')`
   - 스키마 수준 권한: `p.class = 3 AND p.major_id = SCHEMA_ID('HMP')`
   - hmp 는 받는 사람 이름을 못 볼 수 있다. 그때는 DBA 가 이름으로 바꿔 적는다.
   - 2026-12-09 에 `ERPH202611A` 에서는 vplus40 에게 준 GRANT 13건이 있었다.
5. 이 PC `D:` 의 여유가 약 3GB 이상인지 본다. export · preExport · after 가 각각 약 0.7GB 다. 2026-12-11 현재 41GB.
6. S4 비교 스크립트 `%J%\s4_compare.py` 가 있는지 본다(2026-12-11 만듦). 시험 `test_t2_reexport_same` 의 비교를 경로 인자로 받게 옮긴 것이다. DB 에 접속하지 않는다.

### S1. 1434 export (약 1.5~3분 · 원본은 읽기만)

```
python -m hmpdb export --config %C%\export_1434_ERP_HMP.json
```

결과는 `%J%\export\sqlh-1434-ERP-HMP\` 이다(manifest · schema · data · state · report).

**S2 로 가는 조건** — 모두 맞아야 한다.
1. 종료 코드가 0 또는 1 이다. 2 면 멈춘다(target 에는 쓰지 않았다).
2. 화면과 보고서의 `V1 결과` 가 `통과` 다. `변동` 이면 S2 로 가지 않고 S1 을 다시 한다(§9).
3. 「이대로 import 하면 ④ 가 오류 515(또는 545)로 실패」 줄이 없다.
   - 이 줄은 행이 있는 `data` 표에 NOT NULL·DEFAULT 없는 omit 칸이 있다는 뜻이다. 그대로 가면 ④ 에서 ROLLBACK 된다.
   - 실행 담당자가 그 표를 `structure_only` 로 둘지, 그 칸을 export 할지 정해 규칙을 고친 뒤 S1 을 다시 한다.
4. 경고 수와 개인정보 칸 수를 2026-12-10 기준과 견준다.
   - 기준(dev/TODO.md R-3): V1 통과 · 경고 65(자동 omit 57 · NOT NULL 민감 8) · 미분류 0 · 개인정보 칸 45. 12/10 보고서 파일은 정리 때 지웠다.
   - 미분류 표가 생겼으면 표마다 처리(5만 행 이하면 `data`)와 칸을 보고, 실행 담당자가 처리를 정한다.
   - 늘어난 항목은 실행보고서에 적는다.
5. 필요 용량을 다시 계산한다. 보고서의 import 파일 크기 × 6(데이터) · × 10(로그)이다. D7 값보다 크면 그 값으로 DBA 에게 다시 확인받는다.

실측: 2026-12-10 77초 · 2026-12-11 시험 export 174~181초.

### S2. 23302 import (약 25분 · 트랜잭션 하나)

```
python -m hmpdb import --config %C%\import_23302_ERPH202611B_HMP.json
```

1. 접속·권한·판·정렬을 확인하고, import 폴더(S1 결과)의 manifest 와 파일 해시를 확인한다.
2. 「대상 DB 이름을 직접 입력하세요」에 `ERPH202611B` 를 입력한다(D8).
3. 확인 메시지를 읽는다. source · target 정보, import 폴더, preExport 기준 폴더, 필요 용량이 나온다.
   - 데이터 파일 · 로그 파일 줄에 「모자람」이 있으면 멈춘다.
   - 「필요」 값이 S1-5 에서 DBA 가 확인한 값보다 크면 멈춘다.
   - tempdb 줄(파일 크기 · 최대 크기)을 보고 D7 의 tempdb 여유와 맞는지 본다.
   - 이 값들은 실행보고서에 적는다.
4. 「진행하시겠습니까? (y/N)」에는 3 의 판정을 통과했을 때만 `y` 를 입력한다. 그 밖의 답이면 쓰지 않고 멈춘다.
5. preExport: 대상의 지금 `HMP` 를 `%J%\pre\ERPH202611B_HMP_<시각>\` 에 export 한다. 실제 폴더 이름은 이때 화면에 나온다.
6. 트랜잭션 순서: BEGIN TRANSACTION → ① 보관 → ② DROP → ③ schema → ④ data → ⑤ 보관 값 되돌림 → ⑥ FK → ⑦ 모듈·확장 속성 → ⑧ 다음 값 → ⑨ V2 → COMMIT.

**진행 중**
- BEGIN 부터 V2 결과가 나올 때까지(약 20분) 화면에 아무것도 나오지 않을 수 있다.
- 도구에는 잠금 대기 시간 제한도 쿼리 시간 제한도 없다. preExport 가 끝나고 40분이 지나도 V2 출력이 없으면 실행 담당자가 DBA 에게 확인을 부탁한다. DBA 는 `sys.dm_exec_requests` 에서 hmpdb 세션의 `wait_type`(LCK_M_*) · `blocking_session_id` 를 본다.
- 막는 세션이 있으면 그 세션을 정리하거나, import 창에서 Ctrl+C 를 누른다. 도구가 ROLLBACK 하고 종료 코드 2 를 낸다.

**판정**
- 성공: 화면과 보고서에 `COMMIT` 이 있고 종료 코드가 0 또는 1 이다. 보고서는 `%J%\reports\import_ERPH202611B_<시각>.md` 다.
- 실패(종료 코드 2): 도구가 ROLLBACK 한다. 대상은 import 전 그대로다.
  - ROLLBACK 은 약 10분 걸릴 수 있고(2026-12-10 dry-run 586초), 끝날 때까지 대상 표는 잠겨 있다.
  - 보고서의 실패 위치·오류를 보고 원인을 고친 뒤 다시 실행한다.
  - 실패 위치가 ⑨ V2 이고 불일치가 「표 건수·체크섬 다름」뿐이면, 원본이 export 중에 바뀐 것으로 보고 1434 쓰기가 적을 때 S1 부터 다시 한다.
  - 실패 위치가 `COMMIT` 이면 COMMIT 을 보낸 뒤 연결이 끊긴 것이라 이미 COMMIT 되었을 수 있다. S3 verify 를 돌려 불일치가 0 이면 COMMIT 된 것으로 보고 S3~S5 를 이어 간다. 불일치가 있으면 대상을 다시 export 해 preExport 폴더와 같은지 확인한다.
- 프로세스가 강제로 끝나면 연결이 끊겨 서버가 트랜잭션을 되돌린다. 설정 폴더에 `import_ERPH202611B_HMP.running` 표지 파일이 남고, 다음 import 가 알리고 지운다.

실측: 2026-12-10 T2 import 1,454초(약 24분, 확인·preExport 약 90초 포함).

### S3. verify (약 30초 · 쓰지 않음)

```
python -m hmpdb verify --config %C%\import_23302_ERPH202611B_HMP.json
```

COMMIT 한 대상을 S1 export 와 다시 비교(V2)한다. 불일치가 있으면 종료 코드 2 다. 0 또는 1 이면 통과다.

### S4. 대상 다시 export 해 비교 (약 5분 · 쓰지 않음)

```
python -m hmpdb export --config %C%\export_23302_ERPH202611B_HMP_after.json
python %J%\s4_compare.py %J%\export\sqlh-1434-ERP-HMP %J%\pre\ERPH202611B_HMP_<시각> %J%\after\23302-ERPH202611B-HMP
```

- export 조건: 종료 코드 0 또는 1. 이 설정의 `rules` 는 S1 과 같은 `HMP.rules.yml` 이다(다르면 바이트 비교가 성립하지 않음).
- `s4_compare.py` 는 2026-12-10 T2 확인(`test_t2_reexport_same`)의 세 비교를 한다. 기준을 S1 export(원본) · preExport 폴더(import 전 대상) · after 로 바꾼 것이다.
  1. `schema\` · `data\` 파일이 원본과 바이트 단위로 같다. 원본에 없는 대상 고유 객체의 파일은 빼고 본다.
  2. 시퀀스·IDENTITY 다음 값이 원본 값 이상이고, import 전 대상 값 이상이다. 그대로 둔 `structure_only` 표의 IDENTITY 는 import 전 값 그대로다.
  3. 원본에 없는 대상 고유 객체(표·모듈·시퀀스)가 import 전과 같다. preExport 는 대상 고유 표를 처리 「target_only」로 적으므로, 표는 처리 칸이 아니라 표 파일 해시로 비교한다.
- `s4_compare.py` 종료 코드: 0 = 세 숫자 모두 0 · 1 = 차이 있음(목록 앞 30건 출력) · 2 = 세 폴더 중 완료되지 않은 export 가 있음(manifest status 가 ok 아님 · 비교하지 않음). 2026-12-11 에 가짜 manifest 로 세 경우를 확인했다.
- 세 숫자가 모두 0 이어야 한다. 어긋나면 COMMIT 은 이미 끝났으므로, 실행보고서에 목록을 적고 실행 담당자와 원인을 본다(되돌림은 §7).

### S5. 끝난 뒤

1. DBA: S0-4 와 같은 조회를 다시 하고 `perm_before_…` 와 비교해 빠진 GRANT·DENY 를 다시 준다(D9).
2. 대상 DB 를 쓰는 앱을 다시 켜는 일이 있으면 실행 담당자가 한다.
3. 실행보고서 `works\2026\202612\20261211\HMP_스키마_동기화_실행보고서.md` 를 쓴다. 단계별 시각·종료 코드, S1 경고 비교, 확인 메시지 값, V2 결과, S4 비교 결과, preExport 폴더, 권한 비교를 적는다.
4. 실행 담당자에게 결과를 알린다.

## 6. 개인정보 · 비밀정보

- **실행 담당자와 git 저장소(`hmp20261116A`)는 개인정보 담당자다(2026-12-11 사용자).** 그래서 개인정보와 비밀정보도 일반 데이터처럼 평문으로 다룬다. 가리거나 빼거나 git 에서 따로 떼어 두지 않는다.
- export · preExport · after 폴더에는 개인정보 칸과, `ai_column_value.values_json` 에 든 비밀번호·해시·API 키가 평문으로 들어간다(2026-12-11 사용자 결정). 비밀값 칸 자체(`datasource.db_password` 등)는 규칙 파일대로 omit 또는 `structure_only` 로 처리된다(D3).
- 비밀번호가 평문으로 있는 곳(비밀 저장소가 정해질 때까지 `json` 공급자):
  - 설정 3개(`hmpdb-sync\20261211\conf`)
  - 시험 설정 `20261209\dev\tests\conf` 의 json 3개
- 폴더 권한: `hmpdb-sync` 와 `tests\conf` 는 2026-12-11 에 실행 사용자만 쓰게 상속 권한을 끊어 두었다. 필요 없으면 `icacls <폴더> /reset /T` 로 되돌린다.

## 7. 되돌리기

| 언제 | 방법 |
|---|---|
| import 중 실패 | 도구가 ROLLBACK 한다. 할 일 없음. 실패 위치가 `COMMIT` 이면 S2 판정대로 확인한다 |
| COMMIT 뒤 결과를 되돌려야 할 때 (완전 복원) | D10 의 DB 백업이 있으면 DBA 가 그것으로 복원한다 |
| COMMIT 뒤 결과를 되돌려야 할 때 (preExport) | 아래 「preExport 로 되돌리기」. **이 방법은 시험하지 않았고, import 전 상태로 완전히 돌아가지는 않는다** |

**preExport 로 되돌리기**

1. `%C%\import_23302_ERPH202611B_HMP.json` 을 같은 폴더에 복사해 되돌림용 설정을 만든다.
2. 복사본을 고친다.
   - `path`: S2 의 preExport 폴더(`..\pre\ERPH202611B_HMP_<시각>`)
   - `import.dropTargetOnlyObjects`: `true`. 이번 import 가 새로 만든 표·모듈·시퀀스를 지우기 위해서다. `false` 면 남는다.
   - `import.keepRows`: `[]` 그대로.
   - `preExport`: 그대로. 실행마다 새 폴더에 쓰므로 이전 P 폴더를 덮지 않는다.
3. 이 설정으로 S2 와 같은 순서(확인 · `y` · 약 25분 잠금)로 import 하고 S3 verify 를 한다.

**돌아오지 않는 것** — S2 보고서의 「되돌려지지 않는 것」 절에 나온다.
- 이번 import 가 지운 행, PK 없는 표, 칸이 없어진 표의 omit 칸 값(NULL·DEFAULT 로 들어감)
- 다시 만든 `structure_only` 표에서 대상에만 있던 칸의 값
- 형식이 바뀐 칸의 값
- 시퀀스·IDENTITY 다음 값(내려가지 않음)
- 다시 만든 객체의 권한(D9)
- preExport 뒤에 대상에 들어온 쓰기

그래서 preExport 폴더는 결과를 확인할 때까지 지우지 않는다.

## 8. 시간 (어림)

| 단계 | 시간 |
|---|---|
| S0 사전 점검(DBA 확인 포함) | 약 5분 |
| S1 export · 경고 확인 | 약 5분 |
| S2 import(확인 · preExport · COMMIT) | 약 25분(그중 잠금 약 23분 · 실패하면 ROLLBACK 까지 최대 약 35분) |
| S3 verify | 약 30초 |
| S4 다시 export · 비교 | 약 5분 |
| S5 권한 확인 · 보고서 | 약 10분 |
| 합계 | 약 50분 |

## 9. 위험

| 위험 | 대응 |
|---|---|
| 대상 디스크(데이터·로그·tempdb)가 모자라 파일이 못 늘어남(오류 1105·9002) | 도구가 ROLLBACK 한다. D7 · S1-5 · S2-3 에서 미리 확인한다. ROLLBACK 해도 늘어난 파일은 줄지 않는다 |
| 1434 가 S1 동안 바뀜(V1 「변동」) | S2 로 가지 않고 S1 을 다시 한다. 변동 표의 manifest 건수·체크섬은 파일을 쓴 뒤 다시 읽은 값이라 파일과 다를 수 있고, 그대로 import 하면 ⑨ V2 에서 ROLLBACK 될 가능성이 높다. 도구는 「변동」 export 의 import 를 막지 않는다. 이 경로는 시험하지 않았다 |
| V1 이 「통과」여도 export 중 행 수가 그대로인 UPDATE 가 있었음 | ⑨ V2 「표 건수·체크섬 다름」으로 ROLLBACK 된다. 1434 쓰기가 적을 때 S1 부터 다시 한다 |
| 행이 있는 `data` 표의 NOT NULL·DEFAULT 없는 omit 칸 | ④ 오류 515/545 → ROLLBACK. S1-3 에서 미리 멈추고 규칙을 고친다 |
| 원본 구조가 2026-12-10 뒤로 바뀌어 `structure_only` 표를 다시 만들어야 함 | 같은 이름의 칸만 되돌린다. 원본에만 있는 NOT NULL·DEFAULT 없는 칸이 있으면 오류 515 로 ROLLBACK 된다. 보고서의 표·칸을 보고 대상 칸을 먼저 맞춘다 |
| 다른 세션의 잠금 때문에 import 가 끝없이 기다림 | S0-2 에서 DBA 가 미리 확인한다. 진행 중에는 S2 「진행 중」대로 한다 |
| 다시 만든 객체의 권한이 없어짐 | D9 · S0-4 · S5-1 |
| 시험하지 않은 경로를 탐 | 이번 설정은 T2 와 서버 · 스키마 이름 · 규칙 파일 · `keepRows` 없음이 같다. 비밀 공급자만 다르다(`json` 으로 COMMIT 은 처음). 결과보고서 §6 의 미시험 경로 중 이번에 탈 수 있는 것은 넷이다: preExport 로 되돌리기(§7), V1 「변동」 export 의 import(위), invalid 항목이 다시 시도에서 성공하는 경우(보고서에 그 절이 나오면 객체를 확인), 판·정렬이 달라 멈추는 것(§1) |
