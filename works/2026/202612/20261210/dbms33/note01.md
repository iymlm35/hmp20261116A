# ERPH202611A → ERPH202611B 복제 (192.168.1.21:23302)

- 작성: 2026-12-10
- 대상 서버: `192.168.1.21,23302` = `VPC033\MSSQL2022DEV` (SQL Server 2022, 16.0.1000.6)
- 원본: `ERPH202611A` — 192.168.1.23·192.168.1.151 의 앱이 몇 초마다 씀 → **원본을 멈추지 않는 방식**이어야 함
- 사본: `ERPH202611B` (같은 인스턴스)

## 1. 방식

| 방식 | 판단 |
|---|---|
| **BACKUP COPY_ONLY → RESTORE … MOVE** | ✅ 채택. A 무중단 · 백업 체인 영향 없음 · B 는 백업 완료 시점 상태 |
| Detach → 복사 → Attach | ❌ A 오프라인 필요(앱 중단) |
| Copy Database Wizard | ❌ SQL Agent 필요 — 이 서버는 에이전트 꺼짐(에이전트 XPs 사용 안 함) |
| DBCC CLONEDATABASE | ❌ 구조만, 데이터 없음, 읽기 전용 |

## 2. 접속 환경

- SSMS 연결 `local_sa` (sa 계정 = sysadmin → 백업·DB 생성 권한 충분). 이름은 local 이지만 원격 서버 연결이다(작업 PC `MYBOOK2024A` = 192.168.1.91).
- 작업 PC 에는 `sqlcmd` 없음 → SSMS 사용. 필요하면 `winget install sqlcmd` 후 `sqlcmd -S "192.168.1.21,23302" -U sa -C`.
- 백업 파일 경로는 **서버(VPC033)의 디스크**다. 작업 PC 경로가 아니다.

## 3. 사전 점검 (A 에 쓰지 않음)

```sql
-- 대상 확인
SELECT @@SERVERNAME AS server_name,                 -- VPC033\MSSQL2022DEV
       DB_ID(N'ERPH202611B') AS b_exists,           -- NULL 이어야 함
       SERVERPROPERTY('InstanceDefaultBackupPath') AS bak_path;

-- 원본 파일·크기·빈 공간
SELECT f.file_id, f.name, f.type_desc, f.physical_name, f.size/128 AS size_mb,
       v.volume_mount_point, v.available_bytes/1048576 AS free_mb
FROM sys.master_files f
CROSS APPLY sys.dm_os_volume_stats(f.database_id, f.file_id) v
WHERE f.database_id = DB_ID(N'ERPH202611A');

-- DB 속성 (owner·broker 는 복원 후 처리에 씀)
SELECT name, recovery_model_desc, is_broker_enabled, is_cdc_enabled, is_encrypted,
       collation_name, compatibility_level, SUSER_SNAME(owner_sid) AS owner
FROM sys.databases WHERE name = N'ERPH202611A';
```

공간 기준:

- 백업 드라이브: 압축 백업 크기(보통 실제 데이터의 20~40%)
- 데이터·로그 드라이브: 위 `size_mb` 합계. 복원하면 로그 파일도 원본에 할당된 크기 그대로 만들어진다.

## 4. 백업

```sql
DECLARE @bak nvarchar(4000) = CONVERT(nvarchar(4000), SERVERPROPERTY('InstanceDefaultBackupPath'))
                            + N'\ERPH202611A_copyonly_20261210.bak';
BACKUP DATABASE [ERPH202611A] TO DISK = @bak
    WITH COPY_ONLY, COMPRESSION, CHECKSUM, STATS = 10;
RESTORE VERIFYONLY FROM DISK = @bak WITH CHECKSUM;
SELECT @bak AS backup_file;
```

## 5. 복원

A 의 파일 목록으로 MOVE 구문을 만든다. 새 파일 이름은 `ERPH202611B_<논리이름>` 이고 폴더는 A 와 같다.

```sql
DECLARE @src sysname = N'ERPH202611A', @dst sysname = N'ERPH202611B';
DECLARE @bak nvarchar(4000) = CONVERT(nvarchar(4000), SERVERPROPERTY('InstanceDefaultBackupPath'))
                            + N'\ERPH202611A_copyonly_20261210.bak';
DECLARE @sql nvarchar(max) = N'RESTORE DATABASE ' + QUOTENAME(@dst)
                           + N' FROM DISK = N''' + @bak + N''' WITH CHECKSUM, STATS = 10';

SELECT @sql += N',' + CHAR(10) + N'  MOVE N''' + name + N''' TO N'''
     + LEFT(physical_name, LEN(physical_name) - CHARINDEX(N'\', REVERSE(physical_name)) + 1)
     + @dst + N'_' + name
     + CASE WHEN type = 1 THEN N'.ldf' WHEN type = 0 AND file_id = 1 THEN N'.mdf'
            WHEN type = 0 THEN N'.ndf' ELSE N'' END + N''''
FROM sys.master_files WHERE database_id = DB_ID(@src);

PRINT @sql;      -- ① 먼저 실행해 B 파일 경로가 A 와 겹치지 않는지 확인
-- EXEC (@sql);  -- ② 확인 후 주석 해제하고 실행
```

- `REPLACE` 는 쓰지 않는다. B 가 이미 있거나 파일이 겹치면 복원이 실패하므로 A 가 보호된다.
- B 의 논리 파일 이름은 A 와 같게 남는다. 동작에는 문제없다. 바꾸려면 `ALTER DATABASE … MODIFY FILE (NAME=…, NEWNAME=…)`.

### SSMS 화면으로 할 때

- **백업**: `ERPH202611A` 우클릭 → 태스크 → 백업
  - 유형은 전체, **복사 전용 백업** 체크
  - 대상은 기존 항목을 제거하고 `<bak_path>\ERPH202611A_copyonly_20261210.bak` 추가
  - 백업 후 확인 · 체크섬 · 백업 압축
- **복원**: 「데이터베이스」 폴더 우클릭 → 데이터베이스 복원
  - 원본은 **장치(Device)** 로 고르고 .bak 선택. 「데이터베이스」로 A 를 고르지 않는다.
  - 대상 이름에 `ERPH202611B` 입력
  - 파일 탭: **「다음으로 복원」 열의 파일 이름을 모두 직접 `ERPH202611B…` 로 바꾼다.** A 의 파일 이름은 DB 이름과 다른 `ERP.mdf` 라서 SSMS 가 자동으로 바꿔 주지 않는다. 「모든 파일을 폴더로 재배치」만 켜면 같은 DATA 폴더에 같은 이름이 들어가 실패한다(아래 「문제 해결」).
  - 옵션 탭: ⚠️ **비상 로그 백업(Take tail-log backup) 해제** — 켜져 있으면 A 가 RESTORING 상태가 되어 앱이 멈춘다
  - 옵션 탭: 기존 DB 덮어쓰기(REPLACE) 해제, 기존 연결 닫기 해제, 복구 상태는 RESTORE WITH RECOVERY

### 예제: 백업 파일이 `D:\zz-works\erph\20261210\local_erph202611A_20261210.bak` 일 때

- 이 경로는 **SQL Server 가 도는 서버(VPC033)의 D: 드라이브**다. 작업 PC(MYBOOK2024A)의 D: 가 아니다.
- SQL Server 서비스 계정이 이 폴더를 읽을 수 있어야 한다. 읽지 못하면 `Operating system error 5(액세스가 거부되었습니다)` 가 난다.

**① 백업 파일 확인** — `master` 에서 실행한다.

```sql
DECLARE @bak nvarchar(4000) = N'D:\zz-works\erph\20261210\local_erph202611A_20261210.bak';

-- 무엇을 언제 백업했나
--   DatabaseName = ERPH202611A, ServerName = VPC033\MSSQL2022DEV 이어야 함
--   IsCopyOnly, HasBackupChecksums, BackupFinishDate 를 본다
RESTORE HEADERONLY FROM DISK = @bak;

-- 안에 든 파일: LogicalName·PhysicalName·Size(바이트)
--   LogicalName 이 A 의 sys.master_files.name 과 같아야 ② 스크립트가 맞다 (같은 서버 A 의 백업이면 같다)
RESTORE FILELISTONLY FROM DISK = @bak;

-- 파일이 읽히는지 (HasBackupChecksums = 0 이면 WITH CHECKSUM 을 뺀다)
RESTORE VERIFYONLY FROM DISK = @bak WITH CHECKSUM;
```

- `HasBackupChecksums = 0`: 백업할 때 체크섬을 켜지 않은 파일이다. 이때 `WITH CHECKSUM` 을 붙이면 VERIFYONLY 와 RESTORE 가 오류로 끝나므로 ①·② 모두에서 뺀다.
- `IsCopyOnly = 0`: 복제에는 문제가 없다. 다만 A 의 다음 차등 백업이 이 파일을 기준으로 삼는다. 차등 백업을 쓰지 않으면 무시한다.

**② 복원** — 5장 스크립트에서 `@bak` 만 이 경로로 바꾼 것이다.

```sql
DECLARE @src sysname = N'ERPH202611A', @dst sysname = N'ERPH202611B';
DECLARE @bak nvarchar(4000) = N'D:\zz-works\erph\20261210\local_erph202611A_20261210.bak';
DECLARE @sql nvarchar(max) = N'RESTORE DATABASE ' + QUOTENAME(@dst)
                           + N' FROM DISK = N''' + @bak + N''' WITH CHECKSUM, STATS = 10';
                           -- HasBackupChecksums = 0 이면 위 줄의 "CHECKSUM, " 을 지운다

SELECT @sql += N',' + CHAR(10) + N'  MOVE N''' + name + N''' TO N'''
     + LEFT(physical_name, LEN(physical_name) - CHARINDEX(N'\', REVERSE(physical_name)) + 1)
     + @dst + N'_' + name
     + CASE WHEN type = 1 THEN N'.ldf' WHEN type = 0 AND file_id = 1 THEN N'.mdf'
            WHEN type = 0 THEN N'.ndf' ELSE N'' END + N''''
FROM sys.master_files WHERE database_id = DB_ID(@src);

PRINT @sql;      -- ① 먼저 실행해 경로 확인
-- EXEC (@sql);  -- ② 확인 후 주석 해제하고 실행
```

`PRINT` 결과는 아래 모양이다. 꺾쇠 안은 ① FILELISTONLY 와 A 의 실제 값으로 채워진다.

```sql
RESTORE DATABASE [ERPH202611B] FROM DISK = N'D:\zz-works\erph\20261210\local_erph202611A_20261210.bak' WITH CHECKSUM, STATS = 10,
  MOVE N'<데이터 논리이름>' TO N'<A 데이터 폴더>\ERPH202611B_<데이터 논리이름>.mdf',
  MOVE N'<로그 논리이름>' TO N'<A 로그 폴더>\ERPH202611B_<로그 논리이름>.ldf'
```

- 확인할 것: `TO` 뒤의 경로가 모두 `ERPH202611B_` 로 시작하는지, 그리고 그 경로가 A 의 파일(① FILELISTONLY 의 PhysicalName)과 하나도 같지 않은지 본다.
- 백업 파일과 B 의 데이터 파일이 같은 D: 드라이브에 있으면, 3장 공간 점검의 `free_mb` 에서 이 .bak 크기만큼 이미 쓰인 상태다.

**③ SSMS 화면으로** — 5장 「SSMS 화면으로 할 때」의 복원과 같다. 원본에서만 다음과 같이 고른다.

- 「장치」 → `…` → 「추가」 → 백업 파일 위치 창에서 `D:\zz-works\erph\20261210` 폴더를 열고 `local_erph202611A_20261210.bak` 를 선택한다.
- 이 창은 **서버의 폴더**를 보여 준다. 폴더가 안 보이면 서비스 계정 권한이나 경로를 확인한다.
- 대상 이름은 백업 안의 DB 이름(`ERPH202611A`)으로 자동으로 채워지므로 **반드시 `ERPH202611B` 로 고친다.**

**같은 경로로 다시 백업할 때**

```sql
-- 폴더 D:\zz-works\erph\20261210 이 서버에 미리 있어야 한다 (BACKUP 은 폴더를 만들지 않음)
-- 같은 이름의 파일이 있으면 FORMAT, INIT 으로 덮어쓴다 (빼면 기존 파일 뒤에 백업 세트가 덧붙음)
BACKUP DATABASE [ERPH202611A]
    TO DISK = N'D:\zz-works\erph\20261210\local_erph202611A_20261210.bak'
    WITH COPY_ONLY, COMPRESSION, CHECKSUM, FORMAT, INIT, STATS = 10;
RESTORE VERIFYONLY FROM DISK = N'D:\zz-works\erph\20261210\local_erph202611A_20261210.bak' WITH CHECKSUM;
```

### 문제 해결: 「파일 … ERP.mdf 을(를) 덮어쓸 수 없습니다. 데이터베이스 'ERPH202611A' 에서 사용하고 있습니다」 (2026-12-10 실제 발생)

- 상황: SSMS 로 예제 파일을 장치에서 골라 대상 `ERPH202611B` 로 복원했더니 「데이터베이스 'ERPH202611B'을(를) 복원하지 못했습니다」가 났다. 상세 오류는 다음과 같다.

  ```
  Microsoft.Data.SqlClient.SqlError: 파일
  'D:\services\ms-sql2022dev\InstanceDir\MSSQL16.MSSQL2022DEV\MSSQL\DATA\ERP.mdf'을(를) 덮어쓸 수 없습니다.
  데이터베이스 'ERPH202611A'에서 사용하고 있습니다.
  ```

- 원인: A 의 물리 파일 이름이 `ERP.mdf` 다(A 를 `ERP` 백업에서 복원해 만든 흔적). SSMS 는 파일 이름에 DB 이름이 들어 있을 때만 새 이름으로 바꿔 주므로, B 의 「다음으로 복원」이 A 의 파일 경로 그대로 남았다.
- 영향: 복원을 시작하기 전에 거부되므로 A 는 그대로이고 B 도 만들어지지 않는다. 다음 쿼리로 확인한다. A 는 ONLINE 이어야 하고, B 는 결과에 나오지 않거나 RESTORING 이다. RESTORING 이면 이름을 확인하고 `DROP DATABASE [ERPH202611B];` 로 지운다.

  ```sql
  SELECT name, state_desc FROM sys.databases WHERE name LIKE N'ERPH202611%';
  ```

- 조치: 파일 페이지의 「다음으로 복원」 열에서 두 줄 모두 파일 이름을 직접 바꾼다. 폴더는 그대로 둔다.
  - `…\DATA\ERP.mdf` → `…\DATA\ERPH202611B.mdf`
  - 로그 줄 → `…\ERPH202611B_log.ldf`
- SQL 로 할 때: 예제 ② 의 스크립트는 `ERPH202611B_<논리이름>` 으로 이름을 만들므로 이 충돌이 생기지 않는다.

### 문제 해결: 「다음으로 복원」 경로 찾기(`…`)에서 DATA 폴더를 고를 수 없음 (2026-12-10 실제 발생)

- 상황: 파일 페이지에서 `…` 를 눌러 「데이터베이스 파일 찾기」 창을 열면, `D:\services\ms-sql2022dev` 아래가 펼쳐지지 않는다. 이때 「D:\services\ms-sql2022dev\InstanceDir\MSSQL16.MSSQL2022DEV\MSSQL\DATA 서버의 지정된 경로에 액세스할 수 없습니다」가 난다.
- 원인(추정): 이 창은 SQL Server 서비스 계정으로 폴더 목록을 읽는다. 서비스 계정에 DATA 폴더의 쓰기 권한은 있지만 상위 폴더(`ms-sql2022dev`)의 목록을 볼 권한이 없어서 펼치지 못하는 것으로 보인다. A 의 파일이 이미 DATA 에 있으므로 복원 자체는 이 폴더에 쓸 수 있다.
- 조치 1 (SSMS): 찾기 창은 쓰지 않는다.
  - 「모든 파일을 폴더로 재배치」 체크를 해제한다.
  - 표의 「다음으로 복원」 칸을 눌러 경로를 직접 입력한다.
    - `ERP` → `D:\services\ms-sql2022dev\InstanceDir\MSSQL16.MSSQL2022DEV\MSSQL\DATA\ERPH202611B.mdf`
    - `ERP_log` → `D:\services\ms-sql2022dev\InstanceDir\MSSQL16.MSSQL2022DEV\MSSQL\DATA\ERPH202611B_log.ldf`
- 조치 2 (SQL, 권장): 경로를 그대로 적어 실행한다. 논리 이름 `ERP`·`ERP_log` 와 DATA 폴더는 파일 페이지에서 확인한 값이다.

  ```sql
  USE master;
  RESTORE DATABASE [ERPH202611B]
  FROM DISK = N'D:\zz-works\erph\20261210\local_erph202611A_20261210.bak'
  WITH MOVE N'ERP'     TO N'D:\services\ms-sql2022dev\InstanceDir\MSSQL16.MSSQL2022DEV\MSSQL\DATA\ERPH202611B.mdf',
       MOVE N'ERP_log' TO N'D:\services\ms-sql2022dev\InstanceDir\MSSQL16.MSSQL2022DEV\MSSQL\DATA\ERPH202611B_log.ldf',
       STATS = 10;
  ```

  - `CHECKSUM` 은 뺐다. SSMS 기본값으로 만든 백업에는 체크섬이 없을 수 있기 때문이다. `RESTORE HEADERONLY` 의 `HasBackupChecksums = 1` 이면 `STATS = 10` 앞에 `CHECKSUM,` 을 넣어도 된다.
  - 끝나면 「메시지」 탭에 `RESTORE DATABASE이(가) … 페이지를 … 초 동안 처리했습니다` 가 나온다.

## 6. 복원 후 처리

B 가 만들어지면 아래 SQL 로 Service Broker · A 를 가리키는 코드 · 복구 모델을 처리한다. 소유자와 권한은 이 장 끝의 「소유권·권한을 A 와 같게 맞추기」에서 A 와 비교하며 맞춘다.

```sql
-- A 가 is_broker_enabled = 1 일 때만
ALTER DATABASE [ERPH202611B] SET NEW_BROKER WITH ROLLBACK IMMEDIATE;

-- B 안에서 A 를 직접 가리키는 코드 (결과가 있으면 그 객체는 여전히 A 를 읽고 씀)
USE [ERPH202611B];
SELECT OBJECT_SCHEMA_NAME(object_id) + N'.' + OBJECT_NAME(object_id) AS obj
FROM sys.sql_modules WHERE definition LIKE N'%ERPH202611A%';
SELECT name, base_object_name FROM sys.synonyms WHERE base_object_name LIKE N'%ERPH202611A%';

-- (선택) 개발용이면 로그 증가 방지
-- ALTER DATABASE [ERPH202611B] SET RECOVERY SIMPLE;
```

- 같은 인스턴스라 로그인 SID 가 같으므로 DB 사용자(`hmp` 등)가 끊기지 않는다. B 에서도 A 와 같은 권한을 가진다.

### SSMS 화면으로 할 때

속성 창에서 값을 바꾼 뒤에는 「확인」을 누르기 전에 위쪽 「스크립트」 버튼으로 실제 실행될 SQL 을 볼 수 있다.

- **B 생성 확인**: 개체 탐색기의 「데이터베이스」를 우클릭 → 새로 고침. `ERPH202611B` 가 보이고, 이름 옆에 `(복원 중...)` 이 붙어 있지 않아야 한다. A 에도 붙어 있지 않은지 함께 본다.
- **소유자** (SQL 로 할 때는 아래 「소유권·권한」 ②):
  - A 의 값 보기: `ERPH202611A` 우클릭 → 속성 → 일반 페이지의 「소유자」
  - B 에 넣기: `ERPH202611B` 우클릭 → 속성 → 파일 페이지 → 「소유자」 칸의 `…` → A 와 같은 로그인 선택 → 확인
- **Service Broker**:
  - A 의 값 보기: `ERPH202611A` 속성 → 옵션 페이지 → Service Broker 묶음의 「Broker 사용」
  - 이 값이 True 이면 B 는 위 `NEW_BROKER` SQL 로 처리한다. 화면에는 `NEW_BROKER` 가 없다. B 의 「Broker 사용」만 True 로 바꾸면 A 와 Broker ID 가 같아서 실패한다.
- **A 를 가리키는 코드**: 화면으로는 모듈 본문을 검색할 수 없으므로 `ERPH202611B` 를 선택하고 「새 쿼리」에서 위 SQL 을 실행한다. 동의어가 몇 개 안 되면 `ERPH202611B` → 동의어 폴더에서 각 항목의 속성 → 「기본 개체」로 확인할 수도 있다.
- **복구 모델(선택)**: `ERPH202611B` 속성 → 옵션 페이지 → 「복구 모델」을 「단순」으로.
- **사용자 연결 확인**:
  - `ERPH202611B` → 보안 → 사용자 에 `hmp` 등 A 의 사용자가 있는지 본다.
  - 서버의 보안 → 로그인 → `hmp` 우클릭 → 속성 → 사용자 매핑 페이지에서 `ERPH202611B` 가 체크돼 있는지 본다. 체크돼 있으면 따로 할 일은 없다.

### 소유권·권한을 A 와 같게 맞추기

#### 복원으로 따라오는 것과 따라오지 않는 것

| 항목 | 저장 위치 | 복원 후 B |
|---|---|---|
| DB 사용자 · DB 역할 · 역할 멤버 | DB 안 | A 와 같음 |
| DB · 스키마 · 개체 권한 (GRANT · DENY) | DB 안 | A 와 같음 |
| 스키마 소유자 | DB 안 | A 와 같음 |
| 사용자 ↔ 로그인 연결 | 사용자의 SID | 같은 인스턴스라 그대로 연결됨. A 에 원래 끊긴 사용자가 있었다면 B 도 끊김 |
| **DB 소유자** | 서버(`sys.databases.owner_sid`) | **복원을 실행한 로그인(sa)으로 바뀜** |
| **TRUSTWORTHY** | 서버 | **복원하면 OFF 로 바뀜** |
| **DB_CHAINING** (DB 간 소유권 체인) | 서버 | **복원하면 OFF 로 바뀜** |
| 로그인 · 서버 역할 · 서버 권한 | 서버 | 같은 인스턴스라 공유. 할 일 없음 |

그래서 **굵게 표시한 세 가지는 꼭 맞추고**, 나머지는 같은지 확인만 한다.

#### ① DB 수준 비교 — 소유자 · TRUSTWORTHY · DB_CHAINING

```sql
USE master;
SELECT d.name,
       SUSER_SNAME(d.owner_sid) AS db_owner,       -- 서버가 아는 소유자
       d.is_trustworthy_on, d.is_db_chaining_on
FROM sys.databases d
WHERE d.name IN (N'ERPH202611A', N'ERPH202611B');

-- DB 안의 dbo 가 어느 로그인인지 (db_owner 와 같아야 정상)
SELECT 'A' AS db, SUSER_SNAME(sid) AS dbo_login FROM ERPH202611A.sys.database_principals WHERE name = N'dbo'
UNION ALL
SELECT 'B', SUSER_SNAME(sid) FROM ERPH202611B.sys.database_principals WHERE name = N'dbo';
```

- 복원 직후의 B 는 대개 `db_owner = sa` 이고, `dbo_login` 은 A 의 소유자로 남아 있다. 이렇게 둘이 어긋난 상태는 아래 ② 를 하면 맞춰진다.
- A 의 `db_owner` 가 NULL 이면 소유자 로그인이 이미 지워진 상태다. 이때는 B 의 소유자를 `sa` 로 둔다.

#### ② DB 수준 적용

```sql
USE master;
-- ① 에서 본 A 의 db_owner 로 바꾼다 (dbo 도 같이 맞춰짐)
ALTER AUTHORIZATION ON DATABASE::[ERPH202611B] TO [<A 의 db_owner>];

-- ① 에서 A 가 1 일 때만 실행
-- ALTER DATABASE [ERPH202611B] SET TRUSTWORTHY ON;
-- ALTER DATABASE [ERPH202611B] SET DB_CHAINING ON;
```

- 예제 — 이번 복원(2026-12-10)에서 ① 결과는 A `db_owner = hmp202611A` · B `db_owner = sa` 이고, TRUSTWORTHY·DB_CHAINING 은 A 가 0 이었다. 그래서 소유자만 바꾼다.

  ```sql
  USE master;
  ALTER AUTHORIZATION ON DATABASE::[ERPH202611B] TO [hmp202611A];
  ```

- 적용한 뒤 ① 을 다시 실행해 A 와 B 의 네 값(`db_owner` · `dbo_login` · `is_trustworthy_on` · `is_db_chaining_on`)이 모두 같은지 본다.

#### ③ DB 안 권한 비교 — 사용자 · 역할 멤버 · 권한 · 스키마 소유자

두 DB 에서 같은 모양의 목록을 만들어 차이만 보여 준다. **0행이면 A 와 같다.**

```sql
USE master;
IF OBJECT_ID('tempdb..#perm') IS NOT NULL DROP TABLE #perm;
CREATE TABLE #perm (db sysname, kind varchar(20), item nvarchar(2000));

DECLARE @tpl nvarchar(max) = N'
USE [{db}];
-- 사용자·역할: 이름 | 종류 | 기본 스키마 | 연결된 로그인
INSERT #perm SELECT DB_NAME(), ''principal'',
       dp.name + N'' | '' + dp.type_desc COLLATE DATABASE_DEFAULT + N'' | '' + ISNULL(dp.default_schema_name, N''-'')
       + N'' | login='' + ISNULL(SUSER_SNAME(dp.sid), N''(없음)'')
FROM sys.database_principals dp
WHERE dp.principal_id > 4 AND dp.is_fixed_role = 0;
-- 역할 멤버 (고정 역할 db_owner 등 포함)
INSERT #perm SELECT DB_NAME(), ''role_member'', r.name + N'' <- '' + m.name
FROM sys.database_role_members rm
JOIN sys.database_principals r ON r.principal_id = rm.role_principal_id
JOIN sys.database_principals m ON m.principal_id = rm.member_principal_id;
-- 권한: 상태 권한 ON 대상 TO 받는이
INSERT #perm SELECT DB_NAME(), ''permission'',
       p.state_desc COLLATE DATABASE_DEFAULT + N'' '' + p.permission_name COLLATE DATABASE_DEFAULT
       + N'' ON '' + p.class_desc COLLATE DATABASE_DEFAULT + N'' ''
       + ISNULL(CASE p.class
                  WHEN 0 THEN N''DATABASE''
                  WHEN 1 THEN OBJECT_SCHEMA_NAME(p.major_id) + N''.'' + OBJECT_NAME(p.major_id)
                              + ISNULL(N''('' + COL_NAME(p.major_id, NULLIF(p.minor_id, 0)) + N'')'', N'''')
                  WHEN 3 THEN SCHEMA_NAME(p.major_id)
                END, CAST(p.major_id AS nvarchar(20)))
       + N'' TO '' + gr.name
FROM sys.database_permissions p
JOIN sys.database_principals gr ON gr.principal_id = p.grantee_principal_id;
-- 스키마 소유자
INSERT #perm SELECT DB_NAME(), ''schema_owner'', s.name + N'' owner='' + USER_NAME(s.principal_id)
FROM sys.schemas s;
';
DECLARE @s nvarchar(max);
SET @s = REPLACE(@tpl, N'{db}', N'ERPH202611A'); EXEC (@s);
SET @s = REPLACE(@tpl, N'{db}', N'ERPH202611B'); EXEC (@s);

-- 건수 (A·B 가 같아야 함)
SELECT db, kind, COUNT(*) AS cnt FROM #perm GROUP BY db, kind ORDER BY kind, db;

-- 차이만 (0행이면 같음)
SELECT side, kind, item FROM (
    SELECT 'A에만' AS side, kind, item FROM (SELECT kind, item FROM #perm WHERE db = N'ERPH202611A'
                                            EXCEPT SELECT kind, item FROM #perm WHERE db = N'ERPH202611B') a
    UNION ALL
    SELECT 'B에만', kind, item FROM (SELECT kind, item FROM #perm WHERE db = N'ERPH202611B'
                                    EXCEPT SELECT kind, item FROM #perm WHERE db = N'ERPH202611A') b
) x
ORDER BY kind, item, side;
```

- 복원으로 DB 안의 것은 모두 따라오므로 **정상이면 0행**이다.
- `A에만` 줄이 나오면 백업 뒤에 A 의 권한이 바뀐 것이다. ④ 에서 A 를 조회해 B 에 넣을 SQL 을 만든다.
- `B에만` 줄은 B 에서 무언가를 따로 바꾼 것이다. 의도한 게 아니면 `REVOKE` · `ALTER ROLE … DROP MEMBER` 로 되돌린다.

#### ④ 차이 적용 — A 를 조회해 B 에 넣을 SQL 만들기 (③ 에 `A에만` 이 나왔을 때)

③ 의 `kind` 에 맞는 쿼리를 **A 에서** 실행하면, 마지막 열에 B 에서 실행할 SQL 이 만들어져 나온다.

| ③ 의 kind | 쿼리 | 만들어지는 SQL |
|---|---|---|
| `principal` | (가) | `CREATE USER [<사용자>] FOR LOGIN [<로그인>] WITH DEFAULT_SCHEMA = [<스키마>];` · `CREATE ROLE …` |
| `role_member` | (나) | `ALTER ROLE [<역할>] ADD MEMBER [<사용자>];` |
| `schema_owner` | (다) | `ALTER AUTHORIZATION ON SCHEMA::[<스키마>] TO [<사용자>];` |
| `permission` | (라) | `GRANT SELECT ON [<스키마>].[<개체>] TO [<사용자>];` (DENY 면 DENY) |

**(가) 사용자·역할 → `CREATE USER` / `CREATE ROLE`**

```sql
USE [ERPH202611A];
SELECT dp.name AS user_name, dp.type_desc,
       SUSER_SNAME(dp.sid) AS login_name, dp.default_schema_name,
       CASE
         WHEN dp.type IN ('S','U','G') AND SUSER_SNAME(dp.sid) IS NOT NULL THEN
              N'CREATE USER ' + QUOTENAME(dp.name) + N' FOR LOGIN ' + QUOTENAME(SUSER_SNAME(dp.sid))
              + ISNULL(N' WITH DEFAULT_SCHEMA = ' + QUOTENAME(dp.default_schema_name), N'') + N';'
         WHEN dp.type = 'S' AND dp.authentication_type = 0 THEN            -- 로그인 없는 사용자
              N'CREATE USER ' + QUOTENAME(dp.name) + N' WITHOUT LOGIN'
              + ISNULL(N' WITH DEFAULT_SCHEMA = ' + QUOTENAME(dp.default_schema_name), N'') + N';'
         WHEN dp.type = 'R' THEN                                           -- 사용자 정의 역할
              N'CREATE ROLE ' + QUOTENAME(dp.name)
              + N' AUTHORIZATION ' + QUOTENAME(USER_NAME(dp.owning_principal_id)) + N';'
       END AS create_sql
FROM sys.database_principals dp
WHERE dp.principal_id > 4 AND dp.is_fixed_role = 0
ORDER BY dp.type, dp.name;
```

- `create_sql` 이 NULL 인 줄은 로그인과의 연결이 끊긴 사용자다. ⑤ 에서 처리한다.

**(나) 역할 멤버 → `ALTER ROLE … ADD MEMBER`**

```sql
USE [ERPH202611A];
SELECT r.name AS role_name, m.name AS member_name,
       N'ALTER ROLE ' + QUOTENAME(r.name) + N' ADD MEMBER ' + QUOTENAME(m.name) + N';' AS add_sql
FROM sys.database_role_members rm
JOIN sys.database_principals r ON r.principal_id = rm.role_principal_id
JOIN sys.database_principals m ON m.principal_id = rm.member_principal_id
WHERE m.name <> N'dbo'                  -- dbo 는 db_owner 에 늘 속함 (추가 불가)
ORDER BY r.name, m.name;
```

**(다) 스키마 소유자 → `ALTER AUTHORIZATION ON SCHEMA`**

```sql
USE [ERPH202611A];
SELECT s.name AS schema_name, USER_NAME(s.principal_id) AS owner_name,
       N'ALTER AUTHORIZATION ON SCHEMA::' + QUOTENAME(s.name)
       + N' TO ' + QUOTENAME(USER_NAME(s.principal_id)) + N';' AS owner_sql
FROM sys.schemas s
WHERE s.schema_id BETWEEN 5 AND 16383   -- dbo·guest·INFORMATION_SCHEMA·sys 와 고정 역할 스키마 제외
ORDER BY s.name;
```

**(라) 권한 → `GRANT` / `DENY`**

```sql
USE [ERPH202611A];
SELECT p.class_desc, p.state_desc, p.permission_name, gr.name AS grantee, x.target,
       CASE p.state WHEN 'W' THEN N'GRANT' ELSE p.state_desc COLLATE DATABASE_DEFAULT END
       + N' ' + p.permission_name COLLATE DATABASE_DEFAULT + x.target + N' TO ' + QUOTENAME(gr.name)
       + CASE p.state WHEN 'W' THEN N' WITH GRANT OPTION' ELSE N'' END + N';' AS grant_sql
FROM sys.database_permissions p
JOIN sys.database_principals gr ON gr.principal_id = p.grantee_principal_id
CROSS APPLY (SELECT CASE p.class
    WHEN 0 THEN N''                                                         -- DB 전체
    WHEN 1 THEN N' ON ' + QUOTENAME(OBJECT_SCHEMA_NAME(p.major_id)) + N'.' + QUOTENAME(OBJECT_NAME(p.major_id))
               + ISNULL(N' (' + QUOTENAME(COL_NAME(p.major_id, NULLIF(p.minor_id, 0))) + N')', N'')  -- 개체·칸
    WHEN 3 THEN N' ON SCHEMA::' + QUOTENAME(SCHEMA_NAME(p.major_id))       -- 스키마
    WHEN 4 THEN N' ON ' + (SELECT CASE t.type WHEN 'R' THEN N'ROLE::' WHEN 'A' THEN N'APPLICATION ROLE::' ELSE N'USER::' END
                                  + QUOTENAME(t.name)
                           FROM sys.database_principals t WHERE t.principal_id = p.major_id)
    WHEN 6 THEN N' ON TYPE::' + (SELECT QUOTENAME(SCHEMA_NAME(t.schema_id)) + N'.' + QUOTENAME(t.name)
                                 FROM sys.types t WHERE t.user_type_id = p.major_id)
  END AS target) x
WHERE gr.name <> N'dbo'
  AND NOT (p.class = 1 AND p.major_id < 0)     -- 시스템 개체에 대한 기본 권한 제외
ORDER BY gr.name, p.class, x.target, p.permission_name;
```

- `COLLATE DATABASE_DEFAULT` 를 빼면 「메시지 451 … add 연산자에서 "SQL_Latin1_General_CP1_CI_AS"과(와) "Latin1_General_CI_AS_KS_WS" 사이의 데이터 정렬 충돌을 해결할 수 없습니다」가 난다(2026-12-10 실제 발생). 원인은 시스템 뷰의 `*_desc` · `permission_name` 칸의 정렬(`Latin1_General_CI_AS_KS_WS`)과 이름 칸의 DB 정렬(`SQL_Latin1_General_CP1_CI_AS`)이 달라서다. 그래서 `*_desc` 칸에 DB 정렬을 붙여 맞춘다. ③ 의 비교 쿼리도 같은 이유로 붙였다.
- `grant_sql` 이 NULL 인 줄은 인증서·키·XML 스키마 같은 드문 종류다. `class_desc` 를 보고 직접 쓴다.
- `GRANT CONNECT TO [사용자]` 처럼 사용자를 만들 때 자동으로 생기는 줄도 섞여 나온다. 다시 실행해도 해롭지 않다.

**적용 방법**

1. 위 쿼리들은 A 의 **전체** 목록을 만든다. B 에 이미 있는 것까지 실행하면 `CREATE USER` · `CREATE ROLE` 이 「이미 있음」 오류를 낸다. 그러니 ③ 에서 **`A에만` 으로 나온 줄과 같은 대상만** 골라 복사한다.
2. 새 쿼리 창 맨 위에 `USE [ERPH202611B];` 를 두고 (가) → (나) → (다) → (라) 순서로 붙여 실행한다. 사용자·역할이 먼저 있어야 멤버·소유자·권한을 줄 수 있다.
3. ③ 을 다시 실행해 차이가 0행인지 확인한다.

#### ⑤ 끊긴 사용자 확인 (로그인과 연결이 끊긴 사용자)

```sql
-- A·B 각각에서 실행 → 결과가 같아야 함 (같은 인스턴스라 보통 0행)
USE [ERPH202611B];
SELECT dp.name, dp.type_desc
FROM sys.database_principals dp
LEFT JOIN sys.server_principals sp ON sp.sid = dp.sid
WHERE dp.type IN ('S', 'U', 'G') AND dp.principal_id > 4
  AND dp.authentication_type <> 0     -- 로그인 없는 사용자(WITHOUT LOGIN)는 제외
  AND sp.sid IS NULL;
```

- B 에만 나오는 사용자가 있으면 같은 이름의 로그인에 다시 연결한다: `ALTER USER [<사용자>] WITH LOGIN = [<로그인>];`

#### SSMS 화면으로 확인할 때

- **소유자**: 6장 「SSMS 화면으로 할 때」의 소유자 항목과 같다.
- **TRUSTWORTHY · DB 간 소유권 체인**:
  - A·B 각각 속성 → 옵션 페이지 → 「기타」 묶음의 「신뢰할 수 있음(Trustworthy)」 · 「데이터베이스 간 소유권 체인 사용」 값을 비교한다.
  - 화면에서는 회색이라 바꿀 수 없으면 ② 의 SQL 로 바꾼다.
- **사용자 권한**:
  - A·B 각각 보안 → 사용자 → 사용자 우클릭 → 속성 → 「소유한 스키마」 · 「멤버 자격」 · 「보안 개체」 페이지를 비교한다.
  - 사용자가 많으면 하나씩 보기 어렵다. ③ 의 SQL 로 한 번에 비교하는 것을 권장한다.
- **로그인별 매핑**: 서버의 보안 → 로그인 → 로그인 우클릭 → 속성 → 「사용자 매핑」 페이지에서 `ERPH202611A` 와 `ERPH202611B` 줄을 하나씩 선택해, 아래 「데이터베이스 역할 멤버 자격」 체크가 같은지 본다.

## 7. 검증

```sql
-- 객체 수: A·B 에서 각각 실행해 비교 → 같아야 함
SELECT type_desc, COUNT(*) AS cnt FROM sys.objects WHERE is_ms_shipped = 0 GROUP BY type_desc ORDER BY 1;

-- 행 수가 다른 표만 보기
WITH a AS (SELECT s.name + N'.' + t.name AS tbl, SUM(p.rows) AS rows
           FROM ERPH202611A.sys.tables t JOIN ERPH202611A.sys.schemas s ON s.schema_id = t.schema_id
           JOIN ERPH202611A.sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0,1)
           GROUP BY s.name, t.name),
     b AS (SELECT s.name + N'.' + t.name AS tbl, SUM(p.rows) AS rows
           FROM ERPH202611B.sys.tables t JOIN ERPH202611B.sys.schemas s ON s.schema_id = t.schema_id
           JOIN ERPH202611B.sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0,1)
           GROUP BY s.name, t.name)
SELECT COALESCE(a.tbl, b.tbl) AS tbl, a.rows AS a_rows, b.rows AS b_rows
FROM a FULL JOIN b ON a.tbl = b.tbl
WHERE ISNULL(a.rows, -1) <> ISNULL(b.rows, -1);
```

- 행 수는 **백업 뒤에 앱이 A 에 쓴 표만** 다른 것이 정상이다(로그·이력 표 등).
- (선택) `DBCC CHECKDB (N'ERPH202611B') WITH NO_INFOMSGS;` — 복원할 때 CHECKSUM 으로 페이지는 이미 검사했다.

## 8. 실패 시 · 마무리

- 실패하면 `DROP DATABASE [ERPH202611B];` 로 B 만 지운다. 실행 전에 이름이 **B 인지 두 번 확인**한다. 위의 모든 단계는 A 를 읽기만 한다.
- 검증이 끝나면 서버 백업 폴더의 `ERPH202611A_copyonly_20261210.bak` 을 지운다(기준점으로 남길 거면 둔다). 5장 예제 경로로 백업했다면 서버의 `D:\zz-works\erph\20261210\local_erph202611A_20261210.bak` 이 대상이다.
- B 접속 문자열: `jdbc:sqlserver://192.168.1.21:23302;databaseName=ERPH202611B`.
- 용도: HMP 스키마 동기화 도구의 시험 대상을 바꾸는 데 쓴다면([HMP_스키마_동기화_계획서.md](../../20261209/HMP_스키마_동기화_계획서.md) §8-2·§9-1), 앱은 A 에 그대로 두고 도구 설정만 B 로 바꾼다.

## 진행 기록

- [ ] 3 사전 점검 — server_name · b_exists · 공간
- [x] 4 백업 — `D:\zz-works\erph\20261210\local_erph202611A_20261210.bak` (전체 · Copy Only · 2026-12-10 10:37:44)
- [x] 5 복원 — ERP.mdf 충돌 · 경로 찾기 불가를 겪은 뒤 완료 (5장 「문제 해결」)
- [ ] 6 복원 후 처리
- [ ] 6 소유권·권한 맞추기 — ① 비교 · ② 적용 · ③ 차이 0행 · ④ 차이 적용(필요할 때) · ⑤ 끊긴 사용자
  - ① 결과(2026-12-10): A `db_owner = hmp202611A` · B `db_owner = sa` · TRUSTWORTHY·DB_CHAINING 은 A·B 모두 0 · `dbo_login` 은 A·B 모두 `hmp202611A`
  - ② 할 일: `ALTER AUTHORIZATION ON DATABASE::[ERPH202611B] TO [hmp202611A];` 만 실행 (TRUSTWORTHY·DB_CHAINING 은 A 가 0 이라 할 일 없음)
- [ ] 7 검증
- [ ] 8 .bak 정리
