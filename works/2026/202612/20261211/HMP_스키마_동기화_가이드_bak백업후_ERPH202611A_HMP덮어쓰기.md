# 가이드 — `ERPH202611B` 를 .bak 로 백업한 뒤 `ERPH202611A` 의 `HMP` 스키마만 덮어쓰기

- 작성일: 2026-12-11
- 읽는 사람: 실행 담당자 · DBA(sa 권한으로 백업·복원하는 사람)
- 서버: `192.168.1.21:23302` (`VPC033\MSSQL2022DEV`, SQL Server 2022 Developer 16.0.1000.6). 두 DB 가 같은 서버에 있다.
- 함께 볼 문서: [B → A 동기화 가이드](HMP_스키마_동기화_가이드_ERPH202611B_to_ERPH202611A.md)(아래 「hmpdb 가이드」). 이 문서는 그 가이드 앞뒤에 .bak 백업·복원을 붙인 것이다. hmpdb 단계(S0~S5)는 그 가이드를 그대로 따른다.

## 0. 요약

**.bak 복원은 DB 전체 단위라서, .bak 만으로는 `HMP` 스키마만 덮어쓸 수 없다.** A·B 에는 `HMP` 말고도 다른 스키마가 있다(§1). 그래서 아래 순서로 한다.

| 순서 | 무엇 | 도구 · 계정 | A 에 쓰나 |
|---|---|---|---|
| P1 | B 를 .bak 로 백업 (요청한 것) | SSMS · sa | 아니오 |
| P2 | A 를 쓰는 앱 2개 정지 | 앱 담당자 | 아니오 |
| P3 | **A 를 .bak 로 백업 (덧붙임 · 권장)** | SSMS · sa | 아니오 |
| P4 | A 의 `HMP` 만 B 기준으로 다시 만들기 | hmpdb · hmp (hmpdb 가이드 S0~S5) | **`HMP` 만** |
| P5 | 앱 다시 켜기 · 확인 | 앱 담당자 · 실행 담당자 | — |

- **P3 을 덧붙인 이유**: 덮어써지는 쪽은 A 다. P1 의 B 백업으로는 A 를 되돌릴 수 없다. 이 작업에서 B 는 읽기만 하므로 바뀌지 않는다.
  - P1 은 원본 시점을 보관하는 용도다.
  - A 를 import 전 그대로 되돌릴 수 있는 수단은 P3 뿐이다. hmpdb 의 preExport 는 완전히 돌아가지 않는다.
- P4 의 hmpdb import 는 `HMP` 스키마 하나에만 쓴다. `VPLUS40` · `dbo` · `hmp_ai` 는 건드리지 않는다.
  - 트랜잭션 하나로 실행되어, 실패하면 ROLLBACK 된다.
  - 오늘 1434 → B 실행에서 COMMIT 까지 검증된 경로다.
- 「덮어쓰기」의 범위는 hmpdb 규칙을 따른다(§3). A 의 `structure_only` 표 데이터(로그 등) · `exclude` 표 · 비밀값 칸은 A 의 것이 남는다.
  - A 의 `HMP` 를 B 와 행까지 완전히 같게 만드는 방법은 §6 「다른 방법」을 본다.
- 시간(어림): 약 1시간 10분이다.
  - P1 · P3 은 각각 20초~6분이다. 압축하면 20초 안팎, 압축하지 않으면 약 6분이다. 실측은 11/25 `ERP` 압축 백업 20초(§2 B2)와 12/10 A 비압축 백업 10:37:44~10:43:38(5분 54초)이다.
  - P4 는 약 50분이고, 그중 A 의 `HMP` 표가 약 23분(실패 시 최대 약 35분) 잠긴다.

## 1. 지금 상태 (2026-12-11 13:00 경 실측 · hmp · 읽기 전용)

조회 출력은 모두 `hmpdb-sync\20261211-B2A\` 에 있다.

| 파일 | 내용 |
|---|---|
| `s0_probe_bak.out` · `s0_probe_bak2.out` · `s0_probe_bak3.out` | 스키마별 객체 · HMP 밖 행 수 · 파일 · 백업/복원 기록 |
| `s0_probe_ERPH202611A.out` | A `HMP` 표 895개 · 3,886,912행 |
| `s0_probe_A_vs_B.out` | A 에 붙은 앱 2개 · 마지막 신호 |

B `HMP` 행 수(3,955,328)는 실행보고서 §1 의 S5 화면 출력이다. 파일로 남기지 않았다.

**두 DB 의 스키마별 객체**

| 스키마 | A 표 · 행 | B 표 · 행 | 비교 |
|---|---|---|---|
| `HMP` | 895 · 약 389만 | 946 · 약 395만 | 다름. 덮어쓸 대상 |
| `VPLUS40` | 631 · 5,035,160 | 631 · 5,035,160 | 표별 행 수 · 모듈 정의 같음. 내용(값)은 비교하지 않았다 |
| `dbo` | 12 · 2 | 12 · 2 | 같음(위와 같은 기준) |
| `hmp_ai` | 4 · 65,536 | 4 · 65,536 | 같음(위와 같은 기준) |
| `VPLUS40_NEW` · `VPLUS40_BAK` | 빈 스키마 | 빈 스키마 | — |

- B 는 2026-12-10 10:37 에 받은 A 의 백업(COPY_ONLY · sa · `D:\zz-works\erph\20261210\local_erph202611A_20261210`)으로 11:04 에 복원한 DB 다. 그래서 `HMP` 밖은 지금도 A 와 같은 것으로 보인다.
- A 의 `HMP` 는 B 를 복사한 뒤에도 앱이 바꿨다: 12/10 21:49 `alert_action` 표를 만들고 `alert_rule` 에 칸을 더했다. 이 두 표는 B 에도 있다.
- A 에는 앱 2개가 가동 중이다(192.168.1.23 `VPC023`:9092 · 192.168.1.151 `DESKTOP-USTQM77`:8080, 마지막 신호 12:59). 자세한 것은 hmpdb 가이드 §2.

**파일 · 권한**

| 항목 | A | B |
|---|---|---|
| 논리 파일 이름 | `ERP` · `ERP_log` | `ERP` · `ERP_log` (같음) |
| 데이터 파일 | `…\MSSQL\DATA\ERP.mdf` 7,880MB(사용 7,873) | `…\MSSQL\DATA\ERPH202611B.mdf` 11,848MB(사용 7,799) |
| 로그 파일 | `…\MSSQL\DATA\ERP_log.ldf` 2,184MB | `…\MSSQL\DATA\ERPH202611B_log.ldf` 6,600MB |
| 파일그룹 | PRIMARY 하나(FILESTREAM · 메모리 최적화 없음) | 같음 |
| 복구 모델 · 정렬 · 호환성 | SIMPLE · `SQL_Latin1_General_CP1_CI_AS` · 160 | 같음 |
| DB 소유자 | `hmp202611A` | `hmp202611A` |
| hmp 계정 | DB 사용자 `hmp`(기본 스키마 `HMP`) · `db_datareader` · `db_datawriter` · `HMP` 스키마 소유자 | 같음 |

- `…` 는 `D:\services\ms-sql2022dev\InstanceDir\MSSQL16.MSSQL2022DEV` 다. 경로는 모두 **서버(VPC033)의 경로**이고, 이 PC 의 경로가 아니다.
- hmp 계정에는 `BACKUP DATABASE` · `CREATE DATABASE` 권한이 없다. 서버 디스크 여유를 보는 권한도 없다. 그래서 P1 · P3 과 디스크 확인은 sa 로 한다.
- 서버 기본 백업 폴더: `D:\services\ms-sql2022dev\InstanceDir\MSSQL16.MSSQL2022DEV\MSSQL\Backup`

## 2. 실행 전에 정할 것

| # | 정할 것 | 제안 | 누가 |
|---|---|---|---|
| B1 | .bak 를 둘 서버 폴더 | `D:\zz-works\erph\20261211\`. 12/10 A 백업과 같은 위치 규칙이다 | 실행 담당자 · DBA |
| B2 | 압축 | `COMPRESSION` 을 쓴다. Developer 판은 지원한다. 11/25 `ERP` 백업이 6,369MB → 1,060MB · 20초였다 | DBA |
| B3 | P3 A 백업 | 받는다. 앱을 멈춘 **뒤**, import **직전**에 받아야 되돌렸을 때 잃는 쓰기가 없다 | DBA |
| B4 | 서버 디스크 여유(서버 `D:`) | 아래 「필요한 공간」보다 많아야 한다. sa 로 §4 P0 조회를 한다 | DBA |
| B5 | P4 의 원본 | B 를 그대로 원본으로 쓴다(제안). .bak 에서 복원한 작업 DB 를 원본으로 쓰려면 §5 를 본다 | 실행 담당자 |
| B6 | hmpdb 가이드의 D1~D9 | 그 가이드 §3 대로 정한다. D5(DB 백업)는 이 문서의 P3 으로 대신한다 | 실행 담당자 · DBA |

**필요한 공간 (서버 `D:` · 어림)**

| 무엇 | 크기 |
|---|---|
| P1 B .bak | 압축하면 약 1.3GB(사용 7.8GB · 11/25 압축 비율 약 6:1). 압축하지 않으면 약 7.8GB |
| P3 A .bak | 압축하면 약 1.3GB. 압축하지 않으면 약 7.9GB |
| P4 A 데이터 파일 증가 | 약 4.2GB(hmpdb 가이드 D4) |
| P4 A 로그 파일 증가 | 약 4.8GB |
| P4 tempdb | 약 4GB |
| (§5 를 고르면) 작업 DB 복원 | 약 18.4GB. 복원은 B 파일 크기(11,848MB + 6,600MB)대로 만든다 |

제안대로(압축 · B 원본) 하면 약 16GB 가 필요하다. import 로 늘어난 A 파일은 COMMIT · ROLLBACK 뒤에도 줄지 않는다.

## 3. 덮어쓰기 범위 — A 의 `HMP` 에서 바뀌는 것과 남는 것

hmpdb 가이드 §2-2 와 같다. 요약하면 다음과 같다.

| 구분 | 결과 |
|---|---|
| `data` 표 606개 | B 의 행으로 바뀐다. 행 수가 다른 표 58개(예: `role_service` 2,990 → 1,293). A 에만 있는 행은 없어진다 |
| B 에만 있는 표 51개 · 모듈 · 시퀀스 | A 에 새로 생긴다 |
| `structure_only` 표 167개 | **A 의 데이터가 남는다**(로그·실행 기록·`datasource` 등). 구조가 다른 10개는 B 구조로 다시 만들고, 같은 이름의 칸만 되돌린다 |
| `exclude` 표 173개 | **A 의 것이 그대로 남는다** |
| omit 칸(비밀값 · `hmp_user.password_hash` 등) | **A 의 값이 남는다**(PK 가 같은 행). B 에만 있는 행은 NULL·DEFAULT 가 된다 |
| 시퀀스 다음 값 | A · B 중 큰 값 |
| 객체 권한(vplus40 GRANT 13건) | 오늘 B 실행에서는 그대로 남았다. S0 · S5 에서 비교한다 |
| `VPLUS40` · `dbo` · `hmp_ai` | 바뀌지 않는다 |

## 4. 실행 순서

### P0. 서버 디스크 확인 (sa · 읽기만)

SSMS 에서 sa 로 접속해 실행한다.

```sql
SELECT DISTINCT vs.volume_mount_point,
       vs.total_bytes / 1048576     AS total_mb,
       vs.available_bytes / 1048576 AS free_mb
FROM sys.master_files AS mf
CROSS APPLY sys.dm_os_volume_stats(mf.database_id, mf.file_id) AS vs
WHERE mf.database_id IN (DB_ID('ERPH202611A'), DB_ID('ERPH202611B'), DB_ID('tempdb'));
```

`free_mb` 가 §2 「필요한 공간」(제안대로면 약 16GB)보다 커야 한다. tempdb 가 다른 드라이브에 있으면, 그 드라이브에 약 4GB 가 있어야 한다.

### P1. B 를 .bak 로 백업 (SSMS · sa · B 는 그대로)

SSMS 에 sa 로 접속해 백업 화면으로 받는다. **기본값 그대로 받으면 복사 전용 · 체크섬 · 압축이 모두 빠진다**(2026-12-11 실측: 기본값으로 받은 파일이 각각 약 7.8GB · 약 6분이었다). 아래 표시한 칸을 반드시 바꾼다.

1. 서버 폴더 `D:\zz-works\erph\20261211\` 이 없으면 먼저 만든다. 서버(VPC033) 탐색기에서 만들거나, 쿼리 창에서 `EXECUTE master.dbo.xp_create_subdir N'D:\zz-works\erph\20261211';` 를 실행한다.
2. 개체 탐색기에서 `ERPH202611B` 를 오른쪽 클릭하고 **태스크 → 백업** 을 고른다.
3. **일반** 페이지
   - 백업 유형: `전체`
   - **「복사 전용 백업」(Copy-only backup) 을 체크한다.** 이후 차등 백업의 기준을 바꾸지 않는다.
   - 대상: `디스크`. 목록에 미리 들어 있는 경로를 **제거**하고, **추가** 로 `D:\zz-works\erph\20261211\ERPH202611B_20261211.bak` 를 넣는다. 목록에는 이 파일 하나만 남긴다. 둘 이상이면 백업이 여러 파일로 나뉘어 저장되어, 복원할 때 모두 있어야 한다.
4. **미디어 옵션** 페이지
   - 「모든 기존 백업 세트 덮어쓰기」(Overwrite all existing backup sets)
   - 안정성: **「완료 후 백업 확인」(Verify backup when finished)** 과 **「미디어에 쓰기 전에 체크섬 수행」(Perform checksum before writing to media)** 을 체크한다. 백업 확인은 파일이 읽히는지를 보는 것이고, 복원은 하지 않는다.
5. **백업 옵션** 페이지
   - 백업 세트 이름: `ERPH202611B full copy-only 2026-12-11`
   - 압축: **「백업 압축」(Compress backup)**. 「서버 기본 설정 사용」을 두면 이 서버에서는 압축되지 않는다.
   - 암호화: 쓰지 않는다(§8).
6. **확인** 을 누른다. 압축하면 20초 안팎이 걸린다. 완료 메시지가 나와야 한다. 확인 단계에서 실패하면 오류 창이 뜬다.
7. 쿼리 창에서 백업 기록을 확인한다.

```sql
SELECT b.database_name, b.backup_start_date, b.backup_finish_date,
       b.is_copy_only, b.has_backup_checksums,
       b.compressed_backup_size / 1048576 AS size_mb, m.physical_device_name
FROM msdb.dbo.backupset AS b
JOIN msdb.dbo.backupmediafamily AS m ON m.media_set_id = b.media_set_id
WHERE b.backup_start_date >= '2026-12-11'
ORDER BY b.backup_start_date;
```

   - 맞는 값: `is_copy_only = 1` · `has_backup_checksums = 1` · `size_mb` 약 1,300(압축) · `physical_device_name` 이 3번에서 넣은 경로.
   - `is_copy_only` 나 `has_backup_checksums` 가 0 이어도 복원은 된다. 다만 체크섬이 없는 파일은 복원·확인할 때 `WITH CHECKSUM` 을 붙이면 오류 3187 이 나므로 빼고 쓴다(§7).

같은 것을 쿼리 창에서 하려면 다음을 실행한다.

```sql
BACKUP DATABASE [ERPH202611B]
TO DISK = N'D:\zz-works\erph\20261211\ERPH202611B_20261211.bak'
WITH COPY_ONLY, COMPRESSION, CHECKSUM, INIT, STATS = 10,
     NAME = N'ERPH202611B full copy-only 2026-12-11';

RESTORE VERIFYONLY
FROM DISK = N'D:\zz-works\erph\20261211\ERPH202611B_20261211.bak'
WITH CHECKSUM;   -- 「The backup set on file 1 is valid.」
```

### P2. A 를 쓰는 앱 정지

1. 앱 담당자가 192.168.1.23:9092 · 192.168.1.151:8080 을 멈춘다.
2. 멈췄는지 확인한다. 아래 **둘 다** 맞아야 P3 으로 간다.
   - (가) hmpdb 가이드 S0-2 의 `s0_check.py`: 60초 동안 행 수 변화가 `{}` 이어야 한다. 하지만 연결은 붙어 있고 잠깐 쉬는 앱도 이 검사를 통과하므로, 이것만으로는 근거가 되지 않는다.
   - (나) DBA 가 sa 로 아래 셋을 돌린다. 모두 0행이어야 한다. hmp 로 돌리면 자기 세션만 보여서 근거가 되지 않는다.

```sql
-- 다른 세션
SELECT session_id, login_name, host_name, program_name
FROM sys.dm_exec_sessions
WHERE database_id = DB_ID('ERPH202611A') AND session_id <> @@SPID;

-- 열린 트랜잭션
SELECT st.session_id
FROM sys.dm_tran_session_transactions AS st
JOIN sys.dm_exec_sessions AS s ON s.session_id = st.session_id
WHERE s.database_id = DB_ID('ERPH202611A') AND st.session_id <> @@SPID;

-- 잠금
SELECT DISTINCT request_session_id
FROM sys.dm_tran_locks
WHERE resource_database_id = DB_ID('ERPH202611A') AND request_session_id <> @@SPID;
```

   하나라도 있으면 P3 으로 가지 않는다.
   - 도구에는 잠금 대기 시간 제한이 없다. 그래서 남은 세션이 있으면 import 가 끝없이 기다릴 수 있다.
   - P3 뒤에 앱이 쓰면 그 쓰기는 되돌림(§7)에서 잃는다. P4 의 S0 에서 세션이 새로 보이면, 앱을 다시 멈추고 P2 확인부터 다시 한 뒤 P3 을 다시 받는다.

### P3. A 를 .bak 로 백업 (SSMS · sa · 앱 정지 뒤 · import 직전)

P1 과 같은 방법이다. 다른 것만 적는다.

1. 시작 전에 P2 (나)의 세 조회를 다시 돌려 모두 0행인지 본다. P1 을 하는 동안 앱이 다시 붙었을 수 있다.
2. 개체 탐색기에서 `ERPH202611A` 를 오른쪽 클릭하고 **태스크 → 백업** 을 고른다.
3. P1 의 3~5번처럼 고른다. 다른 값은 다음 두 가지다.
   - 대상 파일: `D:\zz-works\erph\20261211\ERPH202611A_20261211_before_hmp.bak`
   - 백업 세트 이름: `ERPH202611A full copy-only 2026-12-11 before HMP overwrite`
4. **확인** 을 누른다. 끝나면 P1 의 7번 조회로 기록을 확인한다.
5. 백업이 끝나면 쿼리 창에서 `USE master;` 를 실행하거나 창을 닫는다. A 에 붙은 SSMS 창이 남으면 P4 S0 의 세션 확인에 잡히고, 그 창이 잡은 잠금을 import 가 기다릴 수 있다.

이 파일이 A 를 되돌리는 수단이다(§7). 결과를 확인할 때까지 지우지 않는다.

같은 것을 쿼리 창에서 하려면 다음을 실행한다.

```sql
BACKUP DATABASE [ERPH202611A]
TO DISK = N'D:\zz-works\erph\20261211\ERPH202611A_20261211_before_hmp.bak'
WITH COPY_ONLY, COMPRESSION, CHECKSUM, INIT, STATS = 10,
     NAME = N'ERPH202611A full copy-only 2026-12-11 before HMP overwrite';

RESTORE VERIFYONLY
FROM DISK = N'D:\zz-works\erph\20261211\ERPH202611A_20261211_before_hmp.bak'
WITH CHECKSUM;
```

### P4. A 의 `HMP` 만 덮어쓰기 (hmp · hmpdb)

[hmpdb 가이드](HMP_스키마_동기화_가이드_ERPH202611B_to_ERPH202611A.md) §4 의 S0 ~ S5 를 그대로 한다. 설정 3개는 `hmpdb-sync\20261211-B2A\conf` 에 있다.

| 단계 | 할 일 |
|---|---|
| S0 | 사전 점검 · 권한 기록. P2 에서 앱이 멈췄으므로 행 수 변화는 `{}` 이어야 한다 |
| S1 | B export |
| S2 | A import. 확인 입력은 `ERPH202611A`, 그다음 `y` |
| S3 | verify |
| S4 | A 를 다시 export 해 비교 |
| S5 | 권한 비교 |

P3 과 S2 사이에 앱을 켜지 않는다.

### P5. 끝난 뒤

1. 앱을 다시 켠다(hmpdb 가이드 S5-2). A 의 구조가 B 기준으로 바뀌었다(새 표 51 · 구조 바뀐 표 18). 앱이 시작할 때 스스로 DDL 을 돌릴 수 있다. 12/10 21:49 의 `alert_action` 이 그런 예다. 앱 로그에서 오류가 없는지 본다.
2. .bak 파일 두 개의 보관 기간을 정한다. P3 파일은 앱이 정상인 것을 확인할 때까지 둔다.

## 5. (선택) .bak 를 작업 DB 로 복원해 원본으로 쓰기

P4 의 원본을 B 대신 「P1 .bak 를 복원한 DB」로 하는 방법이다. 예를 들어 P1 뒤에 B 를 다른 용도로 바꿀 계획이 있을 때 쓴다. 이때 A 에 들어가는 내용은 정확히 .bak 시점이 된다. B 를 바꾸지 않으면 결과는 같으므로 기본은 B 를 그대로 쓴다(B5).

1. sa 로 복원한다. 서버 디스크가 약 18.4GB 더 필요하다.

```sql
RESTORE FILELISTONLY
FROM DISK = N'D:\zz-works\erph\20261211\ERPH202611B_20261211.bak';   -- 논리 이름 ERP · ERP_log 확인

RESTORE DATABASE [ERPH202611B_W]
FROM DISK = N'D:\zz-works\erph\20261211\ERPH202611B_20261211.bak'
WITH MOVE N'ERP'     TO N'D:\services\ms-sql2022dev\InstanceDir\MSSQL16.MSSQL2022DEV\MSSQL\DATA\ERPH202611B_W.mdf',
     MOVE N'ERP_log' TO N'D:\services\ms-sql2022dev\InstanceDir\MSSQL16.MSSQL2022DEV\MSSQL\DATA\ERPH202611B_W_log.ldf',
     CHECKSUM, RECOVERY, STATS = 10;
```

2. 같은 서버라 DB 사용자 `hmp` 는 로그인 `hmp` 에 그대로 이어진다.
3. 설정 복사본 두 개를 **같은 `%C%` 폴더에** 만든다. 상대 경로(`path` · `preExport` · `reportPath`)는 설정 파일이 있는 폴더를 기준으로 풀리기 때문에, 다른 폴더에 두면 안 된다.
   - `%C%\export_23302_ERPH202611B_HMP.json` 을 `%C%\export_23302_ERPH202611B_W_HMP.json` 으로 복사한다. 그 안의 `db.database` 를 `ERPH202611B_W` 로, `path` 를 `../export/23302-ERPH202611B_W-HMP` 로 바꾼다.
   - `%C%\import_23302_ERPH202611A_HMP.json` 을 `%C%\import_23302_ERPH202611A_HMP_fromW.json` 으로 복사한다. 그 안의 `path` 만 `../export/23302-ERPH202611B_W-HMP` 로 바꾼다. 나머지(`db.database` = `ERPH202611A` · `preExport` · `reportPath`)는 그대로 둔다.
   - hmpdb 가이드의 명령은 아래처럼 바꿔 쓴다.
     - S1: `python -m hmpdb export --config %C%\export_23302_ERPH202611B_W_HMP.json > %J%\s1_export.out`
     - S2: `python -m hmpdb import --config %C%\import_23302_ERPH202611A_HMP_fromW.json`
     - S3: `python -m hmpdb verify --config %C%\import_23302_ERPH202611A_HMP_fromW.json > %J%\s3_verify.out`
     - S4 비교: `python %T%\s4_compare.py %J%\export\23302-ERPH202611B_W-HMP %J%\pre\ERPH202611A_HMP_<시각> %J%\after\23302-ERPH202611A-HMP > %J%\s4_compare.out`
   - S2 확인 메시지(hmpdb 가이드 S2-2)는 이렇게 본다.
     - `source dbms` 줄이 `DB ERPH202611B_W · 스키마 HMP` 다.
     - `import 폴더` 가 `%J%\export\23302-ERPH202611B_W-HMP` 다.
     - `target dbms` 줄은 그대로 `DB ERPH202611A · 스키마 HMP(있음)` 다.
4. 끝나면 sa 로 `DROP DATABASE [ERPH202611B_W];` 를 실행해 작업 DB 를 지운다.

이 경로(복원한 DB 를 원본으로 hmpdb 실행)는 시험하지 않았다. 다만 원본 DB 이름만 다르고 내용은 B 와 같다.

## 6. 다른 방법 — 쓰지 않는 것이 낫다

| 방법 | 무엇이 되나 | 판단 |
|---|---|---|
| B .bak 를 A 위에 통째로 복원(`RESTORE … WITH REPLACE`) | A 의 **모든 스키마**가 B 와 같아진다. `HMP` 의 로그 · `exclude` 표 · 비밀값 · 앱 등록 행까지 B 의 것(12/10 백업 종료 10:43 시점의 A 복사본 + 오늘 1434 반영)이 된다. 12/10 10:43 뒤 A 에 쌓인 쓰기는 모든 스키마에서 사라진다. B 의 .bak 는 B 의 파일 위치를 기억하므로, A 위에 복원하려면 `MOVE` 로 A 의 파일(`ERP.mdf` · `ERP_log.ldf`)을 지정해야 한다 | 「`HMP` 만」이 아니다. `VPLUS40` · `dbo` · `hmp_ai` 는 행 수와 모듈 정의만 같고, 값은 비교하지 않았다. 몇 분이면 끝나지만, 요청 범위를 넘는다 |
| SSMS 「스크립트 생성」 · 「데이터 가져오기/내보내기」로 `HMP` 만 복사 | 표 946 · 약 395만 행 · 시퀀스 402 · FK 119 를 순서대로 옮겨야 한다 | 트랜잭션 하나로 묶이지 않는다. 그래서 중간에 실패하면 A 의 `HMP` 가 반쯤 바뀐 채 남는다. IDENTITY · 시퀀스 다음 값과 FK 순서도 손으로 맞춰야 한다 |
| hmpdb 규칙 파일을 바꿔 `HMP` 를 행까지 완전히 같게 | `structure_only` · `exclude` 를 `data` 로 바꾸고 비밀값 칸을 `allow` 로 한다 | 시험하지 않았다. 로그 표(약 190만 행)까지 옮겨서 import 가 길어진다. 필요하면 따로 계획한다 |

## 7. 되돌리기

| 언제 | 방법 |
|---|---|
| P4 import 중 실패(종료 코드 2) | hmpdb 가 ROLLBACK 한다. A 의 `HMP` 는 import 전 그대로다. 늘어난 파일 크기는 그대로 남는다. 보고서의 실패 위치가 `COMMIT` 이면 이미 COMMIT 되었을 수 있으니 hmpdb 가이드 S3 verify 로 판정한다. 원인을 확인한 뒤 바로 다시 시도하지 않으면 P5-1 대로 앱을 다시 켠다(구조는 바뀌지 않았다). P3 .bak 는 다시 시도할 때까지 둔다 |
| P4 COMMIT 뒤, A 를 import 전으로 완전히 되돌릴 때 | P3 .bak 로 A 를 통째로 복원한다(아래). 앱이 P2 부터 멈춰 있었으면 잃는 쓰기가 없다 |
| `HMP` 만 대강 되돌릴 때 | hmpdb 가이드 §5 의 preExport 되돌림. 시험하지 않았고, 완전하지 않다 |

**P3 .bak 로 A 복원 (SSMS · sa · 앱 정지 상태에서)**

먼저 P2 처럼 앱을 멈추고, P2 (나)의 세 조회로 남은 연결을 확인한다.

1. 개체 탐색기에서 **데이터베이스** 를 오른쪽 클릭하고 **데이터베이스 복원** 을 고른다.
2. **일반** 페이지
   - 원본: `장치` → `…` → **추가** 로 P3 에서 받은 파일을 고른다. 파일 이름은 P1 7번 조회의 `physical_device_name` 으로 확인한다.
   - 대상 데이터베이스: `ERPH202611A`
   - 복원 계획: 그 파일의 백업 세트(시작 시각이 P3 시각인 것)가 체크되어 있는지 본다.
3. **파일** 페이지: 복원 위치가 A 의 파일(`…\MSSQL\DATA\ERP.mdf` · `…\MSSQL\DATA\ERP_log.ldf`)인지 본다. A 를 A 의 백업으로 되돌리는 것이므로 기본값이 그 경로다. B 의 파일(`ERPH202611B.mdf`)이 보이면 잘못 고른 파일이다.
4. **옵션** 페이지
   - **「기존 데이터베이스 덮어쓰기(WITH REPLACE)」** 를 체크한다.
   - 복구 상태: `RESTORE WITH RECOVERY`
   - 「복원 전 비상 로그 백업 수행」(Take tail-log backup before restore) 이 체크되어 있으면 **해제**한다. A 는 SIMPLE 복구 모델이라 쓸 일이 없다.
   - **「대상 데이터베이스에 대한 기존 연결 닫기」(Close existing connections)** 를 체크한다. 남은 연결의 트랜잭션을 되돌리고 연결을 끊는다.
5. **확인** 을 누른다. 끝나면 §1 의 행 수(A `HMP` 표 895개 · 3,886,912행)로 import 전 상태인지 본다.

같은 것을 쿼리 창에서 하려면 다음을 실행한다.

```sql
USE master;
ALTER DATABASE [ERPH202611A] SET SINGLE_USER WITH ROLLBACK IMMEDIATE;

RESTORE DATABASE [ERPH202611A]
FROM DISK = N'D:\zz-works\erph\20261211\ERPH202611A_20261211_before_hmp.bak'
WITH REPLACE, CHECKSUM, RECOVERY, STATS = 10;   -- 체크섬 없이 받은 파일이면 CHECKSUM 을 뺀다(오류 3187)

ALTER DATABASE [ERPH202611A] SET MULTI_USER;
```

- 같은 DB 이름 · 같은 파일 위치로 복원하므로 `MOVE` 는 필요 없다.
- `WITH ROLLBACK IMMEDIATE` 는 남은 연결의 트랜잭션을 되돌리고 연결을 끊는다. 앱이 꺼져 있는지 먼저 확인한다.
- 이 복원은 A 의 **모든 스키마**를 P3 시점으로 되돌린다. P3 뒤에 `HMP` 밖에 쓴 것이 있으면 그것도 사라진다.

## 8. 개인정보 · 비밀정보

.bak 파일에는 A · B 의 모든 스키마가 평문으로 들어간다. 개인정보와 비밀번호 해시 · API 키도 포함된다. 백업 암호화(`ENCRYPTION`)는 쓰지 않는다(2026-12-11 사용자 결정: 개인정보·비밀정보는 평문 취급). 서버 폴더 `D:\zz-works\erph\20261211\` 의 접근 권한은 DBA 가 관리한다.
