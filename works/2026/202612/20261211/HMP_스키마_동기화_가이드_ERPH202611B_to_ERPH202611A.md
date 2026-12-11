# HMP 스키마 동기화 가이드 — 23302 `ERPH202611B` → 23302 `ERPH202611A`

- 작성일: 2026-12-11
- 읽는 사람: 실행 담당자 · DBA
- 쓰는 프로그램: hmpdb — [README](../20261209/dev/README.md) · 설계 [계획서](../20261209/HMP_스키마_동기화_계획서.md)(판 6)
- 앞선 실행: 오늘 1434 `ERP` → `ERPH202611B` 실행 — [실행계획서](HMP_스키마_동기화_실행계획서.md) · [실행보고서](HMP_스키마_동기화_실행보고서.md). 이 가이드는 그 절차를 원본·대상만 바꿔 쓴다. 같은 내용은 그 문서를 가리키고, A 에서 달라지는 것만 적는다.

## 0. 요약

`ERPH202611B` 의 `HMP` 를 export 하고(읽기만), 그 결과로 `ERPH202611A` 의 `HMP` 를 트랜잭션 하나로 다시 만든다. 실패하면 ROLLBACK 되어 A 는 그대로 남는다.

**A 는 B 와 사정이 다르다.** 실행 전에 아래 넷을 꼭 처리한다.

1. **A 에 앱 2개가 붙어 가동 중이다.** 멈추지 않으면 import 가 잠금을 기다리거나 앱이 약 25분 막힌다(§2 · D1).
2. **A 의 `data` 표 58개는 행이 B 와 다르다.** import 하면 A 쪽 행은 B 의 행으로 바뀐다. 예: `role_service` 2,990 → 1,293, `role` 44 → 18(§2-2 · D2).
3. **데이터 파일 여유가 8MB 뿐이다.** 데이터 파일 약 4.2GB · 로그 파일 약 4.8GB 가 늘어나야 하고, tempdb 도 약 4GB 필요하다. 서버 디스크는 DBA 가 확인한다(D4).
4. 앱이 쓰는 DB 이므로, 완전 복원이 필요하면 import 전에 DBA 가 **DB 백업**을 받는다(D5).

| 단계 | 시간(어림) |
|---|---|
| 전체 | 약 50분 |
| A 의 `HMP` 표가 잠기는 시간 | 약 23분. 실패하면 ROLLBACK 까지 최대 약 35분 |

근거는 2026-12-10 시험 T2 다. T2 의 대상 `ERPH202611B` 는 그때 A 의 복사본이었고, 구조가 다른 `structure_only` 표가 이번과 같은 10개였다. T2 import 는 1,454초 걸렸다.

## 1. 대상

| 구분 | 서버 | DB | 스키마 | 계정 | 이번 작업에서 |
|---|---|---|---|---|---|
| source | `192.168.1.21:23302` (`VPC033\MSSQL2022DEV`) | `ERPH202611B` | `HMP` | hmp | **읽기만**. 설정에 `import.allowWrite` 가 없다 |
| target | 같은 서버 | `ERPH202611A` | `HMP` | hmp | 스키마 전체를 다시 만든다(규칙상 남기는 것은 남김) |

- 1434 `ERP` 에는 접속하지 않는다.
- `ERPH202611B` 는 오늘 11:09 에 1434 `ERP` 를 COMMIT 한 상태다. 그래서 A 의 결과는 1434 기준과 거의 같다.
  - 다른 점은 B 에서 시퀀스 다음 값이 더 컸던 8개다. 이 값은 A 의 값과 비교해 큰 쪽으로 맞춰진다.
  - B 의 `structure_only` · `exclude` 표 데이터와 omit 칸 값은 export 되지 않는다. 이것들은 A 의 것이 남는다.
- B 를 쓰는 앱은 없다(12/10 확인). S1 export 부터 S2 import 가 끝날 때까지 B 를 바꾸지 않는다.

## 2. A 지금 상태 (2026-12-11 13:00 실측 · hmp · 읽기 전용)

조회 출력은 `hmpdb-sync\20261211-B2A\s0_probe_*.out` 3개와 `perm_now_ERPH202611A_HMP.txt` 에 있다.

| 항목 | A | 참고: B(오늘 import 뒤) |
|---|---|---|
| 판 · 정렬 · 호환성 | 16.0.1000.6 · `SQL_Latin1_General_CP1_CI_AS` · 160 | 같음 |
| 복구 모델 | SIMPLE | SIMPLE |
| 표 | 895개 · 약 389만 행 | 946개 |
| 시퀀스 · 스칼라 함수 · 인라인 표 함수 · 뷰 · 프로시저 | 388 · 41 · 5 · 2 · 1 | 402 · 49 · 5 · 2 · 1 |
| 데이터 파일 | 7,880MB 중 7,872MB 사용(여유 약 8MB) | — |
| 로그 파일 | 2,184MB 중 23MB 사용 | — |
| 객체 권한 | vplus40 GRANT 13건(B 와 같은 목록) | 13건 |
| 60초 동안 행 수 변화 | `scheduler_history` +33 · `metric_snapshot` +4 | 0 |

### 2-1. A 를 쓰는 앱 (`HMP.deployment_module_instance`, 상태 `UP`)

| 호스트 | 포트 | 등록 | 마지막 신호 |
|---|---|---|---|
| 192.168.1.23 `VPC023` | 9092 | 2026-12-08 14:44 | 2026-12-11 12:59:35 |
| 192.168.1.151 `DESKTOP-USTQM77` | 8080 | 2026-12-11 09:10 | 2026-12-11 12:59:30 |

2026-12-10 시험을 B 로 옮긴 것도 이 두 앱을 멈출 수 없었기 때문이다.

### 2-2. import 가 A 에서 바꾸는 것 (B 의 export 기준 처리)

| 처리 | 표 | A 에서 일어나는 일 |
|---|---|---|
| `data` | 606 | 다시 만들고 B 의 행을 넣는다. A 에 없는 37개는 새로 만든다. 행 합계는 A 859,171 → B 938,302 |
| `structure_only` | 167 | A 의 데이터를 남긴다. 그중 구조가 B 와 다른 10개는 데이터를 보관했다가, 다시 만든 표에 같은 이름의 칸만 되돌린다(아래) |
| `exclude` | 173 | 건드리지 않는다(A 에 모두 있음) |
| 새 표 | 51 | B 에만 있는 표다(`data` 37 · `structure_only` 14). A 에만 있는 표는 0개다 |
| 모듈 · 시퀀스 | — | B 기준으로 맞춘다. B 가 스칼라 함수 8개 · 시퀀스 14개 더 많다 |

**구조가 다른 `structure_only` 표 10개** — ① 보관 단계에서 tempdb 임시 표로 복사된다. 복사가 오래 걸리는 단계다.
- `log_service` 723,183행
- `test_approval_event` 10,798
- `test_run_step` 56,840
- `user_session` 8,069
- `security_audit` 1,616
- `msg_history` 790
- `ai_tool_log` 296
- `test_run` 140
- `collab_push_subscription` 0
- `test_result` 0

이 밖에 구조가 다른 `data` 표가 8개 있다. 이 표들은 어차피 B 의 것으로 다시 만든다.

**행이 바뀌는 `data` 표** — A 와 B 의 행 수가 다른 표가 58개다. 행 수가 같아도 내용이 다를 수 있다. A 에만 있는 행은 없어진다.

| 표 | A | B | 표 | A | B |
|---|---|---|---|---|---|
| `label` | 353,454 | 412,115 | `role_service` | 2,990 | 1,293 |
| `message` | 49,611 | 59,647 | `service` | 1,031 | 943 |
| `code_i18n` | 35,943 | 40,652 | `program` | 648 | 585 |
| `config` | 4,046 | 7,294 | `role` | 44 | 18 |
| `config_def` | 561 | 969 | `role_i18n` | 64 | 12 |
| `notification` | 1,019 | 2,925 | `user_role` | 105 | 148 |
| `hmp_user` | 7 | 17 | `deployment_module_instance` | 2 | 1 |
| `QRTZ_TRIGGERS` · `QRTZ_JOB_DETAILS` · `QRTZ_CRON_TRIGGERS` | 각 11 | 각 16 | `user_preference` · `employee_dept` | 6 · 6 | 5 · 5 |

- 58개 전체 목록은 `20261211-B2A\s0_probe_data_rows.out` 에 있다.
- `hmp_user.password_hash` 는 omit 칸이다.
  - A 에 이미 있는 사용자는 A 의 값으로 되돌려진다.
  - A 에 없고 B 에만 있는 사용자(B 17명 · A 7명)는 이 칸이 NULL 또는 DEFAULT 가 된다. 로그인이 필요하면 따로 비밀번호를 정한다.
- `deployment_module_instance` 는 앱 등록 표다. A 의 두 앱 행이 B 의 행 1개로 바뀐다. 앱을 다시 켜면 자기 행을 다시 등록하는지 실행 담당자가 확인한다.

## 3. 실행 전에 정할 것

아래 제안은 오늘 B 실행과 같은 설정이다. 설정 3개는 `hmpdb-sync\20261211-B2A\conf` 에 만들어 두었다. 비밀번호는 `json` 공급자이고, 오늘 쓴 23302 설정과 같은 값이다.

| # | 정할 것 | 제안 | 누가 |
|---|---|---|---|
| D1 | 앱 정지 · 실행 시각 | §2-1 의 두 앱을 멈춘 뒤 실행한다. 대상 표가 최대 약 35분 잠긴다 | 실행 담당자(앱 담당자에게 요청) |
| D2 | A 에만 있는 `data` 행(§2-2) | B 로 덮는다(`keepRows: []`). 남겨야 할 행이 있으면 아래 「A 의 행을 남기려면」을 본다 | 실행 담당자 |
| D3 | 규칙 파일 | `20261209\dev\examples\HMP.rules.yml` 을 그대로 쓴다. 오늘과 같다 | 실행 담당자 |
| D4 | 서버 디스크 | 데이터 파일 약 4.2GB · 로그 파일 약 4.8GB 증가와 tempdb 약 4GB 를 감당할 여유가 있는지 확인한다. import 파일 약 0.7GB × 6 · × 10 어림에서 지금 여유를 뺀 값이다. hmp 는 디스크 빈 공간을 볼 수 없다. 늘어난 파일은 COMMIT·ROLLBACK 뒤에도 줄지 않는다 | DBA |
| D5 | DB 백업 | import 전에 `ERPH202611A` 를 백업한다. preExport 로는 완전히 돌아가지 않는다(§5) | DBA |
| D6 | `import.preExport` | 둔다: `20261211-B2A\pre\` | 실행 담당자 |
| D7 | `import.dropTargetOnlyObjects` | `false`. A 에만 있는 표는 0개다. 모듈·시퀀스 중 A 에만 있는 것이 있으면 지우지 않고 보고만 한다 | 실행 담당자 |
| D8 | 확인 입력(대상 DB 이름 · `y`) | 실행 담당자가 직접 입력한다. Claude 에게 맡기면 오늘처럼 두 단계로 한다(실행계획서 §5 「Claude 가 실행할 때」의 DB 이름을 `ERPH202611A` 로 바꿈) | 실행 담당자 |
| D9 | 객체 권한 | S0 에서 기록하고 S5 에서 비교한다. 오늘 B 에서는 13건이 그대로 남았다 | DBA |

**A 의 행을 남기려면 (D2)**
- (가) import 설정의 `keepRows` 에 표와 PK 조건을 적는다. 이 기능은 시험하지 않았다(결과보고서 §6).
- (나) 규칙 파일 사본을 만들어 그 표를 `structure_only` 로 바꾸고, S1 · S4 export 에 그 사본을 쓴다. 그러면 그 표는 A 의 데이터가 그대로 남는다. 다만 구조가 B 와 다르면 같은 이름의 칸만 남는다.
- 어느 쪽이든 오늘 시험·실행한 설정과 달라진다.

## 4. 실행 순서

명령 프롬프트(cmd)에서 `20261209\dev` 폴더로 가서 실행한다.

```
cd /d D:\root\docs\DEV\vsc_workspaces\hmp202061112-hmpcoms\hmp20261116A\works\2026\202612\20261209\dev
set J=d:\root\docs\DEV\vsc_workspaces\hmp202061112-herp\hmpdb-sync\20261211-B2A
set C=%J%\conf
set T=d:\root\docs\DEV\vsc_workspaces\hmp202061112-herp\hmpdb-sync\20261211
```

| 설정 | 하는 일 |
|---|---|
| `%C%\export_23302_ERPH202611B_HMP.json` | S1. B export → `%J%\export\23302-ERPH202611B-HMP` |
| `%C%\import_23302_ERPH202611A_HMP.json` | S2 · S3. A import · verify(`allowWrite true` · preExport `%J%\pre` · `keepRows []` · `dropTargetOnlyObjects false` · 보고서 `%J%\reports`) |
| `%C%\export_23302_ERPH202611A_HMP_after.json` | S0 · S4 · S5. A 읽기 전용 점검 · import 뒤 export → `%J%\after\23302-ERPH202611A-HMP` |

### S0. 사전 점검 (약 5분 · 쓰지 않음)

1. D1~D9 가 정해졌는지 확인한다. 특히 두 앱이 멈췄는지(D1), DBA 의 디스크 확인(D4)과 백업(D5)이 끝났는지 본다.
2. 앱이 멈췄는지 확인한다. 아래 명령은 복구 모델 확인, 권한 기록, 60초 동안의 행 수 변화 측정을 한다.
   ```
   python %T%\s0_check.py . %C%\export_23302_ERPH202611A_HMP_after.json %J%\perm_before_ERPH202611A_HMP.txt 60 > %J%\s0_check.out
   type %J%\s0_check.out
   ```
   - 마지막 줄의 `changed in 60s: {}` 가 비어 있어야 한다. 13:00 측정에서는 `scheduler_history` · `metric_snapshot` 이 늘었다.
   - 복구 모델은 `SIMPLE`, 권한은 13건이어야 한다.
3. DBA 가 서버 상태 권한이 있는 계정으로 세션 · 열린 트랜잭션 · 잠금이 0행인지 본다. 조회문은 실행계획서 §5 S0-2 (나)와 같고, DB 이름만 `ERPH202611A` 로 바꾼다. hmp 로 돌리면 자기 세션만 보여 근거가 되지 않는다.
4. 이 PC `D:` 여유가 약 3GB 이상인지 본다(export · preExport · after 각 약 0.7GB). 13:00 현재 39GB 다.

### S1. B export (약 3분 · B 는 읽기만)

```
python -m hmpdb export --config %C%\export_23302_ERPH202611B_HMP.json > %J%\s1_export.out
type %J%\s1_export.out
```

**S2 로 가는 조건** — 모두 맞아야 한다.
1. 종료 코드가 0 또는 1 이다.
2. `V1 결과: 통과` 가 나온다.
3. 「④ 가 오류 515(또는 545)로 실패」 줄이 없다.
4. 오늘 11:11 B export 와 같다.
   - 경고 70건: 미분류 0 · 자동 omit 57 · NOT NULL 민감 칸 8 · 변동 0 · 목록에만 5. 「목록에만 5」는 B 에 없는 `bak_…` exclude 표 5개다.
   - 개인정보 칸 45개 · 표 15개.
   - 표: data 606 · structure_only 167 · exclude 173. 파일 1,566개.
   - 다르면 B 가 그 사이 바뀐 것이다. 원인을 확인한 뒤 진행한다.

### S2. A import (약 25분 · 트랜잭션 하나)

**백그라운드로 돌리지 않고, 창을 닫지 않는다.**

```
python -m hmpdb import --config %C%\import_23302_ERPH202611A_HMP.json
```

1. 「대상 DB 이름을 직접 입력하세요」에 `ERPH202611A` 를 입력한다.
2. 확인 메시지를 읽는다.
   - `target dbms` 줄이 `DB ERPH202611A · 스키마 HMP(있음)` 인지, `import 폴더` 가 `%J%\export\23302-ERPH202611B-HMP` 인지 본다.
   - 데이터 파일 줄: 빈 공간 약 8MB · 늘어나야 할 양 약 4.2GB 가 나올 것이다. 이 양을 D4 에서 DBA 가 확인한 여유와 견준다.
   - 로그 파일 줄: 늘어나야 할 양 약 4.8GB.
   - 「모자람」이 있거나 D4 여유보다 크면 `y` 를 입력하지 않는다.
3. 「진행하시겠습니까? (y/N)」에 `y` 를 입력한다.
4. 진행 순서는 preExport(약 2분 · `%J%\pre\ERPH202611A_HMP_<시각>\`) → BEGIN → ① 보관(구조가 다른 표 10개 복사) → ② DROP → ③~⑧ → ⑨ V2 → COMMIT 이다.
   - BEGIN 부터 V2 까지 약 20분 동안 화면에 출력이 없을 수 있다.
   - preExport 가 끝나고 40분이 지나도 V2 출력이 없으면 DBA 가 `sys.dm_exec_requests` 에서 이 세션의 `wait_type` · `blocking_session_id` 를 본다. 막는 세션이 있으면 정리하거나 Ctrl+C 를 누른다. Ctrl+C 를 누르면 도구가 ROLLBACK 한다.

**판정** (실행계획서 §5 S2 판정과 같음)
- 성공: `COMMIT` 이 나오고 종료 코드가 0 또는 1 이다.
  - `V2: 불일치 0건` 이어야 한다.
  - 규칙상 차이는 대략 exclude 표 173 · omit 칸 값 · 행 있는 structure_only 표 · 시퀀스 다음 값이 나온다. A 의 값이라 B 때의 231건과 숫자는 다를 수 있다.
- 실패(종료 코드 2): ROLLBACK 된다. 최대 약 10분 걸리고, 그동안 표는 잠겨 있다. A 는 import 전 그대로다. 보고서의 실패 위치·오류를 본다.
- 실패 위치가 `COMMIT` 이면 이미 COMMIT 되었을 수 있다. S3 verify 로 판정한다.

### S3. verify (약 1분 · 쓰지 않음)

```
python -m hmpdb verify --config %C%\import_23302_ERPH202611A_HMP.json > %J%\s3_verify.out
type %J%\s3_verify.out
```

불일치가 0 이면 통과다(종료 코드 0 또는 1). 오늘 B 에서는 1회째가 연결 끊김(오류 20047)으로 실패했다. 같은 오류면 몇 분 뒤 다시 돌린다.

### S4. A 다시 export 해 비교 (약 5분 · 쓰지 않음)

```
python -m hmpdb export --config %C%\export_23302_ERPH202611A_HMP_after.json > %J%\s4_export.out
python %T%\s4_compare.py %J%\export\23302-ERPH202611B-HMP %J%\pre\ERPH202611A_HMP_<시각> %J%\after\23302-ERPH202611A-HMP > %J%\s4_compare.out
type %J%\s4_compare.out
```

- `<시각>` 은 S2 화면의 `preExport 폴더` 이름이다.
- 세 숫자가 모두 0 이어야 한다: schema·data 다른 파일 · 다음 값 낮음 · 바뀐 대상 고유 객체.
- `s4_compare.py` 의 종료 코드 2 는 세 폴더 중 완료되지 않은 export 가 있다는 뜻이다.

### S5. 끝난 뒤

1. 권한을 비교한다.
   ```
   python %T%\s0_check.py . %C%\export_23302_ERPH202611A_HMP_after.json %J%\perm_after_ERPH202611A_HMP.txt 5 > %J%\s5_check.out
   fc %J%\perm_before_ERPH202611A_HMP.txt %J%\perm_after_ERPH202611A_HMP.txt
   ```
   `fc` 가 「차이 없음」이어야 한다. 빠진 GRANT 가 있으면 DBA 가 다시 준다.
2. 앱을 다시 켠다(실행 담당자).
   - A 의 구조가 B(1434) 기준으로 바뀌었다: 새 표 51 · 구조가 바뀐 표 18 · 행이 바뀐 data 표 58.
   - 앱 버전이 이 구조와 맞는지, `deployment_module_instance` 에 다시 등록되는지 확인한다.
3. 결과를 기록한다. 실행보고서 형식(오늘 [실행보고서](HMP_스키마_동기화_실행보고서.md))으로 단계별 시각·종료 코드, 확인 메시지 값, V2, S4, 권한 비교를 적는다.

## 5. 되돌리기

| 언제 | 방법 |
|---|---|
| import 중 실패 | 도구가 ROLLBACK 한다. 할 일 없음 |
| COMMIT 뒤 (완전 복원) | D5 백업으로 DBA 가 복원한다 |
| COMMIT 뒤 (preExport · 시험하지 않음 · 완전하지 않음) | 아래 순서. 돌아오지 않는 것은 실행계획서 §7 과 같다: 지운 행의 omit 칸 값, 다시 만든 structure_only 표에서 A 에만 있던 칸, 다음 값, 권한, preExport 뒤의 쓰기 |

**preExport 로 되돌리는 순서**
1. `%C%\import_23302_ERPH202611A_HMP.json` 을 복사한다.
2. 복사본에서 `path` 를 `..\pre\ERPH202611A_HMP_<시각>` 으로, `import.dropTargetOnlyObjects` 를 `true` 로 바꾼다. `true` 여야 이번 import 가 새로 만든 표 51개 등이 지워진다.
3. 이 설정으로 S2 · S3 을 다시 한다.

이번 import 는 구조가 다른 `structure_only` 표 10개를 다시 만든다. 그래서 B 때보다 돌아오지 않는 칸이 생길 수 있다. 이 손실은 S2 보고서 「되돌려지지 않는 것」에 나온다. preExport 폴더는 결과를 확인할 때까지 지우지 않는다.

## 6. 개인정보 · 비밀정보

오늘 실행계획서 §6 과 같다. 개인정보·비밀정보는 평문으로 다룬다(2026-12-11 사용자 결정).

| 평문이 있는 곳 | 내용 |
|---|---|
| `20261211-B2A\conf` 설정 3개 | 비밀번호 |
| `export` · `pre` · `after` 폴더 | 개인정보 칸과 `ai_column_value.values_json` 의 비밀값 |

`hmpdb-sync` 폴더는 실행 사용자만 접근하도록 막혀 있고, `20261211-B2A` 도 이 권한을 물려받았다.
