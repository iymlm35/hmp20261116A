# hmpdb TODO (계획서: ../HMP_스키마_동기화_계획서.md)

상태: [ ] 할 일 · [~] 진행 중 · [x] 완료(검증함)

## 단계 0 — 준비
- [x] 0-1 규칙 파일 초안 `examples/HMP.rules.yml` (§5-2)
- [x] 0-2 분류 CSV → `types_file` 생성 (`HMP.table_types.csv`)
- [x] 0-3 민감 칸 목록 확정 — NOT NULL 민감 칸 표(행 있음 3개)는 `structure_only` (§3-3)
- [x] 0-4 트랜잭션 안에서 못 쓰는 객체(전체 텍스트 인덱스 등) 유무 확인 — 1434·23302 모두 전체 텍스트 인덱스·카탈로그 0 · 메모리 최적화 표 0 · FileTable 0 · 다른 스키마에서 가리키는 FK 0 (12/10)

> 확인: 1434 export 133초 · V1 통과 · 경고 107(NOT NULL 민감 칸 10 = 계획서 실측 12표·14칸 − structure_only 3표 4칸) · 23302 export 128초 · 두 번 export 비교에서 schema/ 1,319개 동일(다른 것은 운영 DB 의 실제 데이터 변경 7표·시퀀스뿐)

## 단계 1 — 설정 · 비밀 · 접속 · 카탈로그
- [x] 1-1 `config.py` 필수 키 · 모르는 키 멈춤 · 설정 파일 기준 상대 경로 · 파라미터 덮기 (§5-1)
- [x] 1-2 `secrets.py` json · env · prompt (§5-1)
- [x] 1-3 `conn.py` 서버 확인(expectServer·DB·판 16) · 읽기 전용 강제 · 쓰기 연결(autocommit · BEGIN/SAVE/COMMIT 직접 · XACT_ABORT 전환 · 모든 결과 집합 오류 수집) · 권한 부족 오류 분류 (§5-3 · §6-1)
- [x] 1-4 `catalog.py` 표·칸·제약·인덱스·FK·CHECK·시퀀스·사용자 형식·모듈·확장 속성·다음 값·의존 순서(dm_sql_referenced_entities) (§5-3)

## 단계 2 — 결정적 DDL
- [x] 2-1 `ddl.py` 표 파일(칸 원본 순서 · COLLATE · 이름 없는 제약 정규화 · 인덱스) · FK 파일(상태 보존) · 시퀀스(START WITH 없음) · 형식 · 모듈 파일(SET → GO → CREATE OR ALTER → GO) · 확장 속성 · 00_schema (§3-1)
- [x] 2-2 스키마 이름 바꾸기(리터럴·주석 밖 식별자만 · 대소문자 구분 · 남으면 멈춤) (§5-3) — 단위 시험 3개(test_unit.py rename_*) 통과

## 단계 3 — 결정적 데이터
- [x] 3-1 `rules.py` 표 처리(types_file → patterns → 미분류) · 칸(omit → allow → 자동 omit) · `columns.hash` 멈춤 (§5-2)
- [x] 3-2 `data.py` 리터럴(제어 문자 · nvarchar(max) 시작 · 형식별) · PK 순 · 버킷(SHA-256) · IDENTITY_INSERT · 지원 안 하는 형식 멈춤 (§3-2)

## 단계 4 — export 흐름
- [x] 4-1 `exporter.py` ①~④ · 경로 표시 · 다른 export 덮지 않음 · 이전 파일 지움(schema/data/state) · manifest(기준값 · columns · bucket_over_rows · 파일 해시) (§4-1 · §2)
- [x] 4-2 V1(건수 재읽기 2회 · 객체 수 · 모듈 해시 · 민감 칸 · 미분류 · 자동 omit · NOT NULL 민감 칸 경고) (§6-3)
- [x] 4-3 `report.py` 보고서(md·json) · 종료 코드 · 권한 부족 표시 (§6-3)

## 단계 5 — import
- [x] 5-1 ① 접속 · allowWrite · 권한 검사(스키마 있음/없음 · preExport) · 판·정렬·호환성
- [x] 5-2 ② 경로 · manifest 상태 · 파일 해시 · keepRows PK · 사용자 형식 비교 · 이름 바꾸기 준비
- [x] 5-3 ③ 대상 DB 이름 입력 · 용량 계산 · 확인(confirm) 메시지 · y 만 진행
- [x] 5-4 preExport(따로 연 읽기 전용 연결 · 새 폴더 · manifest 처리 규칙 · 대상 고유 표 · 실패 판정 · 되돌려지지 않는 것)
- [x] 5-5 진행 중 표지 파일 · BEGIN · ① 보관 · ② 떼기/DROP · ③ schema · ④ data(1,000줄) · ⑤ 되돌림 · ⑥ FK · ⑦ 모듈·확장 속성 · ⑧ state · invalid 다시 시도(저장점 · 5회) · ROLLBACK 경로
- [x] 5-6 형식이 바뀐 칸 보고 · 지운 확장 속성 보고

## 단계 6 — 검증
- [x] 6-1 `verify.py` V2(객체 수 · 객체 해시 · 모듈 해시·SET · 건수·체크섬 · keepRows #src · 확장 속성 · 다음 값) · 규칙상 차이 셈
- [x] 6-2 `verify` 명령 · 종료 코드

## 단계 7 — 시험 (§9-1)
- [x] 7-1 시험 hook 자리 ①~⑤ · hook 받은 import 는 COMMIT 안 함 · 보고서 표시
- [x] 7-2 시험 설정 JSON(접속·스키마는 설정에서만) — tests/conf · conftest 는 스키마 이름을 설정에서만 읽음
- [x] T6 안전장치 · T19 설정 검사 · T15 의존 순서 · T7 민감 칸 · T17 ② 조회 끼워 넣기 — test_10_safety 11/11 통과(12/10 · 270초)
- [x] T4 · T5 ① ② · T16 ① ② · T17 ① · T18 · T20 · T21 ② (실패 경로 · HMP 그대로) — 12/10 ERPH202611B: test_10 11 + test_20 14 = **25/25 통과**(2시간 6분). 마지막 `test_zz_target_unchanged` 로 대상 HMP 다시 export 가 기준(tgt_before)과 같음을 확인. 긴 시험: T5 ① 2,380초 · T18 1,840초 · T20 ② 530초 · T16 ②/T17 ① 3개 각 400~440초 · T4 413초 · T5 ② 393초
- [x] T2 실제 import(COMMIT) · T21 ① · T9 측정 — 12/10 16:23 ERPH202611B: test_30 **7/7 통과**(32분). import 1,454초 · V2 불일치 0 · COMMIT · 종료 코드 1 · 규칙상 차이 231(exclude 표 173 · structure_only 표(행 있음) 45 · 시퀀스 다음 값 8 · omit 칸 값 5) · verify 같은 건수·종료 코드 1 · V2 객체 수(표 773 · 칸 17,468 · 확장 속성 202 · 시퀀스 402 등) 모두 같음 · 다시 export 의 schema/·data/ 가 1434 export 와 바이트 단위로 같음 · T21 ① P 폴더 `ERPH202611B_HMP_20261210-162336`

> 12/10 02:21 dry-run import(hook 있음 · COMMIT 안 함)가 ① 보관 뒤 멈춘 채 Windows 업데이트 재부팅으로 끊김 → 서버가 되돌림. 재부팅 후 확인: 잠금·임시 표 없음 · 23302 HMP 다시 export 의 schema/ 가 기준(tgt_before)과 바이트 단위로 같음 · data/·state/ 차이는 앱이 쓴 행뿐.
> 23302 HMP 를 쓰는 앱이 가동 중(scheduler_history 등 몇 초마다 씀) → 사용자 결정(12/10): **앱을 멈춘 뒤 시험 진행**(대상에 쓰는 시험 T2·T4·T5·T16·T17①·T18·T20·T21 보류). 대상에 쓰지 않는 시험(단위 · test_10)은 먼저 진행.

> 12/10 사용자 결정: 개인정보 칸은 표시만 하고 일반 데이터처럼 export(`columns.personal_patterns` · manifest `v1.personal` · 보고서 「개인정보 칸」) · T7 은 칸 단위 판정. 반영: rules.py · exporter.py · examples/HMP.rules.yml · 계획서 §3-3·§5-2·§6-3·§9-1 · 단위 시험 11/11. 1434 다시 export: V1 통과 · 자동 omit 92→57 · NOT NULL 민감 칸 10→8 · 개인정보 칸 45(표 15).

## ⏸ 중단 (2026-12-10 09:10 · 사용자 지시)
> 「중단하고 192.168.1.21:23302;databaseName=ERPH202611A 와 hmp 계정을 대치할 것을 준비완료되면 재개 한다」
> 이유: 23302 HMP 에 다른 PC 의 앱 두 개(VPC023 192.168.1.23:9092 · DESKTOP-USTQM77 192.168.1.151:8080)가 붙어 몇 초마다 씀 → 대상에 쓰는 시험을 할 수 없음.
> 중단 때 정리: `_run/`(export·preExport·비교 사본 — 개인정보 칸 포함) 전부 삭제 · 시험 변형 설정 삭제 · 임시 스크립트·비밀번호 환경 파일 삭제. 남긴 것: 소스·시험·규칙·설정(tests/conf 4개)·README 초안.

재개 순서:
- [x] R-1 대신할 대상 DB·계정 받기 → `tests/conf/export_tgt.json`·`import_tgt.json`(host·port·database·user·expectServer·secret.ref) · `examples/import.example.json` · 계획서 §8-2·§9-1 의 대상 표기 바꾸기(스키마 이름은 설정값)
- [x] R-2 새 대상에 쓰는 앱이 없는지(표 행 수가 늘지 않는지) 확인 · 권한(스키마 ALTER·SELECT·INSERT·UPDATE·DELETE·CREATE TABLE 등) 확인
> 12/10 재개: 사용자 「…ERPH202611A 를 대신하는 192.168.1.21:23302;databaseName=ERPH202611B 를 준비하였다」 → 대상 `ERPH202611B`(hmp 계정 그대로). R-1: tests/conf 2개 · examples/import.example.json · 계획서 §2·예시·§8-2·§9-1·결정 7 바꿈(12/09 실측 표는 A 기록이라 둠). R-2: `VPC033\MSSQL2022DEV` · 판 16 · 정렬·호환성 같음 · HMP 표 894 · 60초 동안 행 수 바뀐 표 0 · HMP 스키마 ALTER·CONTROL·DML · CREATE TABLE/VIEW/PROC/FUNC/TYPE 있음.
- [x] R-3 1434 다시 export(`_run/src_export`) · 새 대상 기준 export(`_run/tgt_before`) — 1434 77초 · V1 통과 · 경고 65(자동 omit 57 · NOT NULL 민감 8) · 개인정보 칸 45 / ERPH202611B 86초 · V1 통과 · 경고 120(목록에만 57 포함) · 개인정보 칸 42
> test_20 실행 전 교차 검토(검토 3 · 반박 검증 20): 확인된 지적 19건(겹침 묶어 9) 반영 — T16 ① 확인 메시지 항목(대상 디스크 줄·export 시각·PC·서버 이름·파일 빈 공간) · T21 ② 실패 원인(NOT NULL 민감 칸)·실패 폴더 거부·이전 폴더 해시 · T17 ① 객체·메시지·문장·화면 · T5 ① 불일치가 바꾼 표에서 · T5 ② 대상 표시 · T18 객체 · T20 표별 515 경고 · 남은 표지 파일이면 멈춤 · `_run` 사본·실패 P 폴더 정리. 함께 고친 결함: 시험 hook ② 가 문장 대신 파일 이름을 「문장」으로 보고(importer `_hook_error` 가 마지막 문장을 받게 함).
- [x] R-4 dry-run import(hook 있음 → ROLLBACK) · ① 보관 시간(구조 다른 structure_only 표 복사) 재기 — 1차(12/10 13:18): ⑨ V2 에서 `AttributeError: '_ManifestRules' object has no attribute 'personal'` → ROLLBACK(종료 2). 원인: 개인정보 표시를 넣을 때 V2 가 쓰는 verify._ManifestRules 에 personal() 을 빠뜨림(verify 명령도 같음) → manifest `columns_rules.personal_patterns` 로 판정하게 고침 + 단위 시험 `test_manifest_rules_has_every_rules_method`(12/12). 2차(13:46): **V2 불일치 0 · 규칙상 차이 231(exclude 표 173 · structure_only 표(행 있음) 45 · 시퀀스 다음 값 8 · omit 칸 값 5) · ROLLBACK · 종료 1**. 시간: 확인·preExport 90초 · ① 보관 345초(구조 다른 structure_only 10표 복사) · ② 17초 · ③ 11초 · ④ 285초 · ⑤ 되돌림 397초 · ⑥⑦ 약 3초 · ⑧+V2 약 23초(V2 시작 시각은 기록 안 됨) · ROLLBACK 586초 · 전체 1,758초(29분). 용량 확인(옛 어림 — 데이터·로그 각 import 파일 크기 1배): 1차 시작 때 데이터 파일 빈 공간 21.9MB(늘어나야 할 양 674.7MB · 무제한) · 로그 빈 공간 2,167.7MB · 디스크 빈 공간 「확인하지 못함(권한 없음)」. 1차가 데이터·로그 파일을 키워서 2차 시작 때는 데이터 빈 공간 3,914.5MB(늘어나야 할 양 0.0MB) · 로그 빈 공간 1,914.5MB.
> T2 시험 `tests/test_30_commit.py` 새로 씀(`HMPDB_T2_COMMIT=<대상 DB 이름>` 일 때만 실행 — 실수로 COMMIT 하지 않게): T2 COMMIT·보고서·verify 같은 결과 · structure_only/exclude/대상 고유 표 행(체크섬)과 exclude·대상 고유 표 정의 · PK 맞는 행의 omit 값 · 모듈 SET · 확장 속성(범위 안 표 8·칸 194) · 칸 순서 · 다시 export 바이트 비교·다음 값 · T21 ① P 파일(INSERT 칸에 omit 없음) · T9 10초 간격 로그·데이터·tempdb 측정. 실행 전 교차 검토(검토 2 · 반박 검증 7): 확인된 지적 5건 반영 — 그대로 둔 structure_only 의 IDENTITY 는 import 전 그대로(계획서 T2 줄을 §6-1 ⑧ 에 맞춤) · 확장 속성 범위·표/칸 나눔 · exclude·대상 고유 표 정의 비교 · P 는 파일로 검사.
- [x] R-5 test_10 · test_20 → T2(COMMIT) · T21 ① · T9 → 8-1 · 8-2 · 정리
> T9(12/10): 1434 export 77초 · export 폴더 697.5MB(import 파일 696.6MB) · import 1,455초 · 로그 사용 11.9 → 최대 6,523.9MB(+6,512 · 9.3배) · 데이터 사용 7,878.6 → 최대 11,651.4MB(+3,773 · 5.4배) · COMMIT 직후 끝 표본은 로그 3,964.5MB · 데이터 11,651.4MB, COMMIT(16:47) 약 10분 뒤(16:57 T16 ① 확인 메시지)는 로그 약 19MB · 데이터 7,822MB(지운 표 공간 해제) · 파일 크기·tempdb 크기 그대로(앞선 dry-run 이 이미 키움) · 10초 표본 144개.
> T9 로 고친 결함: 확인 메시지의 필요 용량 어림(데이터·로그 각 1배)이 실제의 1/5~1/9 → `DATA_FACTOR` 6 · `LOG_FACTOR` 10 으로 고치고 두 줄에 필요량 표시(계획서 §6-2). 다시 확인: 단위 12 + T16 ① 3 통과 · 확인 메시지 「필요 4,179.5MB(import 파일 크기 × 6)」「필요 6,965.8MB(… × 10)」.
> T2 뒤 확인: 대상 다시 export 의 schema/·data/ 가 1434 export 와 같음(state/ 다음 값 2파일만 다름 = 규칙상 차이) → 그 export 를 새 `tgt_before` 로 두고 test_zz 통과. test_zz 는 T2 전 기준과 비교하므로 T2 뒤에는 기준을 다시 만들어야 함(README 시험 순서에 적음).

## 단계 8 — 문서
- [x] 8-1 `README.md` 설치 · 설정 · 명령 · 용량 어림 · 실측 시간 · 시험 준비·순서·test_30 실행 조건
- [x] 8-2 결과 보고서 `../HMP_스키마_동기화_결과보고서.md` — 교차 검증(점검 5 · 반박 검증 22): 확인된 지적 20건 반영(요약 문구 · T4/T5 ① 설명 · 로그 배수 9.4 → 9.3 · T9 COMMIT 직후/30분 뒤 값 구분 · R-4 용량 수치 1차/2차 구분 · 시험하지 않은 것 목록 · json 공급자 · util 모듈 · PyYAML). 함께 고친 코드: 단위 시험도 규칙 파일을 설정 경로에서 읽음 · `test_manifest_rules_has_every_rules_method` 가 `build_files` 소스에서 메서드 목록을 읽어 비교 · test_20 의 쓰지 않는 import 삭제.
> 마지막 코드로 전체 다시 실행(12/10 · 27분): **37 통과**(단위 12 · test_10 11 · test_20 14) · test_30 7 건너뜀(`HMPDB_T2_COMMIT` 없음 — 실행 조건 동작). 기준 `tgt_before` 는 T2 뒤 대상으로 다시 만든 것.

## 결과 보고서 뒤 찾은 것 (12/11)
- [x] 비밀번호 누출 검사(값은 출력하지 않고 있는지만 봄): 문서·메모리·소스·임시 파일 0 · export 데이터 파일 `data/ai_column_value.sql` 6개(1434 export · 대상 export · preExport) 에 있음 → 원본 `HMP.ai_column_value.values_json` 이 비밀값 칸(datasource.db_password · hmp_user.password_hash · password_history.password_hash · msg_channel.api_key · 토큰 등) 값을 담음.
- [x] T7 결함 고침: omit 값 원본을 `data` 표만 · 리터럴 전체 일치만 봐서 놓침 → `structure_only` 표 포함 · JSON 안 문자열까지 비교. 고친 T7 이 `ai_column_value.values_json` 등 13칸을 찾음.
- [x] 사용자 결정: `ai_column_value` 그대로 export · `values_json` 과 ID·코드·시험 데이터 12칸을 `tests/conf/t7_allowed.json` 에 넣음 → 단위 12 + test_10 11 통과(5분). 계획서 이력·T7 기준 · 결과 보고서 반영.
- [x] 비밀 공급자(12/11 사용자 「비밀 저장소 확정될 때까지 json 을 이용한다」): 계획서 결정 10 · §5-1 · §11 · README(설정 키 · `icacls` 파일 권한 안내) · 예시 설정 2개 `json`(`<비밀번호>` 자리) · 결과 보고서 §6 · 단위 시험 `test_secret_json_provider` → 13/13.
- [x] 시험 설정도 `json`(12/11 사용자 「시험용 설정도 json 방식을 사용」): `tests/conf` 의 export_src · export_tgt · import_tgt 를 `{"provider": "json", "password": …}` 로(값은 화면·문서에 내지 않음) · `HMPDB_PW_SRC`·`HMPDB_PW_TGT` 안 씀 · `tests/conf` 폴더·파일 권한을 usr21 만(새 파일도 물려받음 확인) · README 시험 절 · 계획서 이력 · 결과 보고서 §6. 확인: 환경변수 없이 기준 export 2개(경고 코드 1 = 자동 omit 경고) · 단위 13 + test_10 11 + test_zz 1 = 25 통과(6분) · test_20 전체 14 통과(28분 · 모두 ROLLBACK · 끝에 대상이 `tgt_before` 와 같음) · 시험이 만든 변형 설정은 남지 않음(`tests/conf` 는 4개 그대로) · `_run`·캐시 지움.
- [x] `json` 전환 교차 검토(12/11 · 4방향 검토 + 지적마다 반박 검증 · 확인 16건 → 고칠 것 8가지 · 기각 4): ① `conftest` 설명 문자열과 `need_env` 가 env 전용(json 이면 아무것도 안 봄 · export_tgt 빠짐) → `need_secret`(세 설정 모두 · json 은 password 없으면 · env 는 변수 없으면 건너뜀) · 시험 3개 호출 이름 바꿈 ② README 파일 권한: PowerShell 에서 `"$env:USERNAME:…"` 는 이름이 빠져 icacls 실패 → `"${env:USERNAME}:…"` 안내 ③ `(R,W)` 만 주면 파일을 못 지움(직접 확인) → `F` ④ 계획서 §5-1 import 예 `env` → `json` ⑤ 결과 보고서 단위 12 → 13(§1 · §3 표) ⑥ 「마지막 전체 27분」 → 12/10 · 12/11 test_20 28분 ⑦ §6-1 누출 검사 문장에 전환 뒤 `tests/conf` · 도구 밖(datasource.yml · 대화 기록) 덧붙임 · §7 정리 ⑧ 메모리 낡은 줄(용량 경고만 → confirm · 칸 판정 순서 hash 뺌 · json 뒤 재시험 숫자). 확인: 원본 export 다시 뜨고 단위 13 + test_10 11 = 24 통과 · test_30 7 건너뜀(실행 조건) · test_20 14 수집 · `need_secret` 4갈래(가짜 설정) 맞음 · `_run`·캐시 지움.
