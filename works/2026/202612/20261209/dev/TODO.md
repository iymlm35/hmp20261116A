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
- [ ] 5-1 ① 접속 · allowWrite · 권한 검사(스키마 있음/없음 · preExport) · 판·정렬·호환성
- [ ] 5-2 ② 경로 · manifest 상태 · 파일 해시 · keepRows PK · 사용자 형식 비교 · 이름 바꾸기 준비
- [ ] 5-3 ③ 대상 DB 이름 입력 · 용량 계산 · 확인(confirm) 메시지 · y 만 진행
- [ ] 5-4 preExport(따로 연 읽기 전용 연결 · 새 폴더 · manifest 처리 규칙 · 대상 고유 표 · 실패 판정 · 되돌려지지 않는 것)
- [ ] 5-5 진행 중 표지 파일 · BEGIN · ① 보관 · ② 떼기/DROP · ③ schema · ④ data(1,000줄) · ⑤ 되돌림 · ⑥ FK · ⑦ 모듈·확장 속성 · ⑧ state · invalid 다시 시도(저장점 · 5회) · ROLLBACK 경로
- [ ] 5-6 형식이 바뀐 칸 보고 · 지운 확장 속성 보고

## 단계 6 — 검증
- [ ] 6-1 `verify.py` V2(객체 수 · 객체 해시 · 모듈 해시·SET · 건수·체크섬 · keepRows #src · 확장 속성 · 다음 값) · 규칙상 차이 셈
- [ ] 6-2 `verify` 명령 · 종료 코드

## 단계 7 — 시험 (§9-1)
- [ ] 7-1 시험 hook 자리 ①~⑤ · hook 받은 import 는 COMMIT 안 함 · 보고서 표시
- [x] 7-2 시험 설정 JSON(접속·스키마는 설정에서만) — tests/conf · conftest 는 스키마 이름을 설정에서만 읽음
- [x] T6 안전장치 · T19 설정 검사 · T15 의존 순서 · T7 민감 칸 · T17 ② 조회 끼워 넣기 — test_10_safety 11/11 통과(12/10 · 270초)
- [ ] T4 · T5 ① ② · T16 ① ② · T17 ① · T18 · T20 · T21 ② (실패 경로 · HMP 그대로)
- [ ] T2 실제 import(COMMIT) · T21 ① · T9 측정

> 12/10 02:21 dry-run import(hook 있음 · COMMIT 안 함)가 ① 보관 뒤 멈춘 채 Windows 업데이트 재부팅으로 끊김 → 서버가 되돌림. 재부팅 후 확인: 잠금·임시 표 없음 · 23302 HMP 다시 export 의 schema/ 가 기준(tgt_before)과 바이트 단위로 같음 · data/·state/ 차이는 앱이 쓴 행뿐.
> 23302 HMP 를 쓰는 앱이 가동 중(scheduler_history 등 몇 초마다 씀) → 사용자 결정(12/10): **앱을 멈춘 뒤 시험 진행**(대상에 쓰는 시험 T2·T4·T5·T16·T17①·T18·T20·T21 보류). 대상에 쓰지 않는 시험(단위 · test_10)은 먼저 진행.

> 12/10 사용자 결정: 개인정보 칸은 표시만 하고 일반 데이터처럼 export(`columns.personal_patterns` · manifest `v1.personal` · 보고서 「개인정보 칸」) · T7 은 칸 단위 판정. 반영: rules.py · exporter.py · examples/HMP.rules.yml · 계획서 §3-3·§5-2·§6-3·§9-1 · 단위 시험 11/11. 1434 다시 export: V1 통과 · 자동 omit 92→57 · NOT NULL 민감 칸 10→8 · 개인정보 칸 45(표 15).

## ⏸ 중단 (2026-12-10 09:10 · 사용자 지시)
> 「중단하고 192.168.1.21:23302;databaseName=ERPH202611A 와 hmp 계정을 대치할 것을 준비완료되면 재개 한다」
> 이유: 23302 HMP 에 다른 PC 의 앱 두 개(VPC023 192.168.1.23:9092 · DESKTOP-USTQM77 192.168.1.151:8080)가 붙어 몇 초마다 씀 → 대상에 쓰는 시험을 할 수 없음.
> 중단 때 정리: `_run/`(export·preExport·비교 사본 — 개인정보 칸 포함) 전부 삭제 · 시험 변형 설정 삭제 · 임시 스크립트·비밀번호 환경 파일 삭제. 남긴 것: 소스·시험·규칙·설정(tests/conf 4개)·README 초안.

재개 순서:
- [ ] R-1 대신할 대상 DB·계정 받기 → `tests/conf/export_tgt.json`·`import_tgt.json`(host·port·database·user·expectServer·secret.ref) · `examples/import.example.json` · 계획서 §8-2·§9-1 의 대상 표기 바꾸기(스키마 이름은 설정값)
- [ ] R-2 새 대상에 쓰는 앱이 없는지(표 행 수가 늘지 않는지) 확인 · 권한(스키마 ALTER·SELECT·INSERT·UPDATE·DELETE·CREATE TABLE 등) 확인
- [ ] R-3 1434 다시 export(`_run/src_export`) · 새 대상 기준 export(`_run/tgt_before`)
- [ ] R-4 dry-run import(hook 있음 → ROLLBACK) · ① 보관 시간(구조 다른 structure_only 표 복사) 재기
- [ ] R-5 test_10 · test_20 → T2(COMMIT) · T21 ① · T9 → 8-1 · 8-2 · 정리

## 단계 8 — 문서
- [~] 8-1 `README.md` 설치 · 설정 · 명령 (초안 작성 · import 시험 뒤 확정)
- [ ] 8-2 결과 보고서 작성
