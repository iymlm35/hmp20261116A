# HMP 스키마 테이블 데이터 유형 분류

> 대상 192.168.1.170:1434 `ERP`.`HMP` · 측정 2026-12-09 · 테이블 951개 · 행 4,205,419 · 7,889.8 MB  
> 192.168.1.21:23302 `ERPH202611A`.`HMP` 는 894개(전부 1434 에 있음) — 표의 `23302` 열이 N 이면 1434 에만 있는 테이블  
> 쓰임: [HMP_스키마_동기화_계획서.md](HMP_스키마_동기화_계획서.md) §5-2 규칙 파일(exclude·structure_only·columns omit)의 근거 · 기계 판독용은 같은 폴더의 `HMP_테이블_데이터유형_분류.csv`

행 수는 `sys.partitions` 기준 추정치, MB 는 사용 페이지 기준(인덱스 포함)이다. 분류는 테이블 이름·컬럼 구성으로 판정했고, 행이 0 인 테이블도 '무엇을 담도록 만들어졌나'로 분류했다.

## 1. 유형 요약

| 유형 | 담는 데이터 | 판정 기준 | 테이블 | 데이터 있음 | 행 | MB | 민감 테이블 | 23302 없음 | 백업 권장 |
|------|-----------|----------|------:|------:|------:|------:|------:|------:|------|
| **기준·코드** | 공통코드·다국어(label/message)·국가·통화·은행·환율·휴일 등 업무 전반이 참조하는 기준값 | 값이 바뀌면 화면·업무가 함께 바뀌는 참조 데이터 | 37 | 18 | 617,399 | 177.8 | 2 | 0 | 구조+데이터 |
| **설정·정책·연결** | 시스템·테넌트 설정, 보안·HTTP·캐시·로그 정책, 데이터소스·외부시스템·API 키, 스케줄 정의, AI 모델·라우팅 | 운영자가 값을 정하고 앱이 읽어 동작을 바꾸는 데이터 | 121 | 45 | 9,668 | 6.0 | 17 | 8 | 구조+데이터 |
| **메뉴·화면·권한·흐름 정의** | 서비스(메뉴)·프로그램·역할·역할별 권한, 화면·폼·리포트·BI 정의, 결재·워크플로·프로세스 정의, 연동 인터페이스 매핑, 엔진(Flowable·Quartz) 정의 | 앱이 '무엇을 어떻게 보여주고 누가 할 수 있나'를 정하는 메타데이터 | 115 | 35 | 17,847 | 8.4 | 1 | 1 | 구조+데이터 |
| **조직·사용자·거래처** | 회사·사업장·부서·조직단위·사원·계정·사용자별 역할/설정/즐겨찾기·거래처·회원 | 사람과 조직, 그에 딸린 계정·권한 부여·개인 설정 | 71 | 27 | 180,936 | 106.0 | 17 | 5 | 구조+데이터 |
| **업무 데이터** | 결재·게시판·문서·스마트문서·협업·회의·프로젝트·설문·티켓·파일 메타·알림·AI 대화 등 사용자가 업무 중 만든 기록 | 사용자 행위로 생기고, 잃으면 되살릴 수 없는 데이터 | 157 | 23 | 9,568 | 11.1 | 7 | 13 | 구조+데이터 |
| **지식·파생** | AI 스키마 컨텍스트·컬럼값·테이블 관계, CRUD 매트릭스, 지식 문서, 분석 결과 | 다른 데이터·소스에서 다시 만들 수 있으나 만드는 데 비용이 드는 데이터 | 21 | 5 | 19,565 | 16.4 | 0 | 0 | 구조+데이터 |
| **개발·운영 메타** | 테이블 설계·DDL 요청·마이그레이션 매핑·배포·CI·핫픽스·컨버전 규칙·스키마 이력 | 개발·배포 과정에서 쌓이는 관리용 데이터 | 61 | 7 | 1,173 | 0.7 | 3 | 12 | 구조+데이터 |
| **시험 정의(자산)** | 시험 시나리오·단계·대상·스위트·데이터셋·케이스 템플릿·품질 점검 정의 | 사람이 만든 시험 자산(정의) | 26 | 15 | 79,650 | 53.4 | 1 | 0 | 구조+데이터 |
| **로그·감사·통계** | 접속·서비스·화면·오류·개인정보 접근 로그, 보안 감사, 요약 통계, 스케줄러·엔진 이력, 변경 이력 | 지나간 사건의 기록. 시간이 지나면 쌓이기만 함 | 76 | 28 | 1,799,173 | 1,352.1 | 2 | 4 | 구조만 |
| **실행 상태** | 세션·토큰·잠금·체크아웃·큐·아웃박스·작업 진행 상태, Flowable 런타임·Quartz 실행 상태 | 그 시점의 실행 상태. 다른 시점에 되살리면 오히려 해로움 | 60 | 7 | 21,516 | 15.8 | 4 | 7 | 구조만 |
| **시험 결과·점검** | 시험 실행 결과·단계·증적·발견사항, 모의 발송(mock_*), 자가진단·품질점검 결과 | 시험·점검을 돌릴 때마다 생기는 결과 | 28 | 11 | 291,180 | 5,968.6 | 3 | 2 | 구조만 |
| **백업·레거시** | 작업 중 SQL 로 떠 둔 사본(_bak_*·bak_*·zz_bak_*·*_bak_*), 이관 전 옛 테이블(_legacy_*) | 운영 테이블의 일회성 사본 | 178 | 139 | 1,157,744 | 173.7 | 10 | 5 | 제외 |
| **합계** | | | 951 | 360 | 4,205,419 | 7,889.8 | 67 | 57 | |

**백업 권장별 합계**

| 권장 | 유형 | 테이블 | 행 | MB |
|------|------|------:|------:|------:|
| 구조+데이터 | 기준·설정·정의·조직·업무·지식·개발·시험정의 | 609 | 935,806 | 379.7 |
| 구조만 | 로그·실행 상태·시험 결과 | 164 | 2,111,869 | 7,336.4 |
| 제외 | 백업·레거시 | 178 | 1,157,744 | 173.7 |

각 유형의 백업 권장 이유:

- **기준·코드** — 구조+데이터. 백업의 핵심. label 41만 행은 버킷 분할
- **설정·정책·연결** — 구조+데이터. 비밀 컬럼이 가장 많은 유형 — §5 처리 필요
- **메뉴·화면·권한·흐름 정의** — 구조+데이터. 변경이 잦고 되돌릴 일이 많은 유형
- **조직·사용자·거래처** — 구조+데이터. 개인정보 집중 — §5 처리 필요
- **업무 데이터** — 구조+데이터. file 은 메타만 — 파일 본문은 디스크라 별도 백업
- **지식·파생** — 구조+데이터. 용량 작음. 재생성 비용 대비 보관이 쌈
- **개발·운영 메타** — 구조+데이터. schema_migration·upgrade_history 는 데이터 필수
- **시험 정의(자산)** — 구조+데이터. 26개 합계 약 53MB
- **로그·감사·통계** — 구조만. 행 수 대부분. 법정 보존은 .bak 등 별도 수단
- **실행 상태** — 구조만. 복구 후 앱이 다시 채움
- **시험 결과·점검** — 구조만. test_run_step 하나가 5.9GB
- **백업·레거시** — 제외. 원본 표를 그때그때 떠 둔 사본이라 export 하지 않음

## 2. 기능 영역 × 유형

| 영역 | 기준·코드 | 설정·정책·연결 | 메뉴·화면·권한·흐름 정의 | 조직·사용자·거래처 | 업무 데이터 | 지식·파생 | 개발·운영 메타 | 시험 정의(자산) | 로그·감사·통계 | 실행 상태 | 시험 결과·점검 | 백업·레거시 | 계 |
|------|------:|------:|------:|------:|------:|------:|------:|------:|------:|------:|------:|------:|------:|
| AI |  | 25 | 6 | 6 | 11 | 11 |  | 2 | 12 | 14 | 2 |  | 89 |
| 업무 공통 |  | 4 | 18 |  | 37 | 7 |  |  | 4 | 2 |  |  | 72 |
| 개발·운영 |  | 6 |  |  |  | 1 | 46 |  | 4 | 6 |  |  | 63 |
| 조직·사용자 |  | 2 |  | 44 | 9 |  |  |  | 1 | 1 |  |  | 57 |
| 시험·품질 |  | 2 |  |  |  |  | 3 | 24 | 1 |  | 23 |  | 53 |
| 프로젝트관리 | 2 |  | 2 | 2 | 34 |  | 6 |  | 4 |  |  |  | 50 |
| 워크플로 엔진 |  | 1 | 12 | 9 |  |  |  |  | 12 | 15 |  |  | 49 |
| 플랫폼 설정 |  | 37 |  |  | 1 |  |  |  | 3 | 2 |  |  | 43 |
| 연동 |  | 13 | 10 |  |  |  | 4 |  | 8 | 7 |  |  | 42 |
| 협업 |  | 3 | 1 | 2 | 27 |  |  |  | 1 | 4 | 3 |  | 41 |
| 메뉴·권한 |  | 3 | 25 | 7 | 2 | 1 |  |  | 1 |  |  |  | 39 |
| 로그·감사 |  | 13 |  |  | 1 | 1 |  |  | 23 |  |  |  | 38 |
| 기준정보 | 35 |  |  |  | 1 |  |  |  |  |  |  |  | 36 |
| 문서 |  | 4 | 8 |  | 20 |  |  |  | 1 | 2 |  |  | 35 |
| 화면·리포트 |  | 3 | 21 | 1 | 1 |  | 2 |  |  | 1 |  |  | 29 |
| 결재 |  | 2 | 5 |  | 10 |  |  |  |  | 1 |  |  | 18 |
| 스케줄러 |  | 3 | 7 |  |  |  |  |  | 1 | 5 |  |  | 16 |
| 게시판 |  |  |  |  | 3 |  |  |  |  |  |  |  | 3 |
| 백업 |  |  |  |  |  |  |  |  |  |  |  | 178 | 178 |

## 3. 크기 상위 20

| 테이블 | 유형 | 행 | MB | 백업 권장 |
|------|------|------:|------:|------|
| test_run_step | 시험 결과·점검 | 122,826 | 5,876.7 | 구조만 |
| log_service | 로그·감사·통계 | 1,030,531 | 544.9 | 구조만 |
| log_privacy | 로그·감사·통계 | 51,871 | 239.2 | 구조만 |
| ai_audit_log | 로그·감사·통계 | 90,209 | 233.2 | 구조만 |
| scheduler_history | 로그·감사·통계 | 443,717 | 182.0 | 구조만 |
| label | 기준·코드 | 410,223 | 109.0 | 구조+데이터 |
| _bak_m2_1122_label | 백업·레거시 | 323,855 | 54.3 | 제외 |
| partner | 조직·사용자·거래처 | 78,543 | 50.4 | 구조+데이터 |
| zz_bak_i18n20261113_label | 백업·레거시 | 265,860 | 44.6 | 제외 |
| ai_gateway_log | 로그·감사·통계 | 58,894 | 43.7 | 구조만 |
| _bak_co78_i18nfill | 백업·레거시 | 353,689 | 39.9 | 제외 |
| test_run_case | 시험 결과·점검 | 66,525 | 39.9 | 구조만 |
| test_evidence | 시험 결과·점검 | 73,555 | 35.6 | 구조만 |
| partner_ext | 조직·사용자·거래처 | 78,543 | 33.6 | 구조+데이터 |
| log_error | 로그·감사·통계 | 698 | 30.2 | 구조만 |
| service_call_log | 로그·감사·통계 | 6,345 | 30.1 | 구조만 |
| message | 기준·코드 | 59,647 | 22.7 | 구조+데이터 |
| test_target | 시험 정의(자산) | 18,849 | 21.4 | 구조+데이터 |
| partner_bank_account | 조직·사용자·거래처 | 19,983 | 18.6 | 구조+데이터 |
| exchange_rate | 기준·코드 | 52,381 | 16.9 | 구조+데이터 |

## 4. 특별 취급 테이블

| 테이블 | 유형 | 행 | 취급 |
|------|------|------:|------|
| label | 기준·코드 | 410,223 | 41만 행 — 버킷 분할 대상 |
| ACT_GE_PROPERTY | 설정·정책·연결 | 8 | Flowable 스키마 버전 — 데이터 필수 |
| auth_policy | 설정·정책·연결 | 4 | JWT 서명키 — 민감 |
| datasource | 설정·정책·연결 | 4 | DB 비밀번호 — 민감 |
| QRTZ_CRON_TRIGGERS | 메뉴·화면·권한·흐름 정의 | 16 | Quartz cron 정의 — 재등록 여부 미확인 → 데이터 포함(소량) |
| QRTZ_JOB_DETAILS | 메뉴·화면·권한·흐름 정의 | 16 | Quartz 작업 정의 — 앱이 scheduler 로 재등록하는지 미확인 → 데이터 포함(소량) |
| QRTZ_TRIGGERS | 메뉴·화면·권한·흐름 정의 | 16 | Quartz 트리거 정의 — 재등록 여부 미확인 → 데이터 포함(소량) |
| partner | 조직·사용자·거래처 | 78,543 | 7.9만 행 · 주민/사업자번호 암호문 — 민감 |
| partner_bank_account | 조직·사용자·거래처 | 19,983 | 계좌번호 암호문·해시 — 민감 |
| partner_ext | 조직·사용자·거래처 | 78,543 | 7.9만 행 · 주민번호 평문 컬럼(rrno) — 민감 |
| user_program_seq | 조직·사용자·거래처 | 0 | 사용자 채번 현재값 |
| domain_extension_data | 업무 데이터 | 1,609 | 업무 엔티티 확장필드 값 |
| entity_version | 업무 데이터 | 324 | 엔티티 버전 스냅샷 |
| file | 업무 데이터 | 2,563 | 파일 메타만 — 본문은 디스크(file_path), 별도 백업 필요 |
| file_upload | 업무 데이터 | 2,222 | 업로드 묶음 메타 — 본문은 디스크 |
| numbering_counter | 업무 데이터 | 0 | 채번 현재값 — 시퀀스와 같은 취급, 데이터 필수 |
| crud_matrix | 지식·파생 | 12,229 | 소스 분석 결과(재생성 가능) |
| dual1 | 개발·운영 메타 | 1 | Oracle DUAL 호환용 1행 |
| schema_migration | 개발·운영 메타 | 34 | 스키마 마이그레이션 이력 — 데이터 필수 |
| upgrade_history | 개발·운영 메타 | 0 | 업그레이드 이력 — 데이터 필수 |
| log_privacy | 로그·감사·통계 | 51,871 | 개인정보 접속기록 — 법정 보존은 .bak 등 별도 수단 |
| log_service | 로그·감사·통계 | 1,030,531 | 103만 행 |
| scheduler_history | 로그·감사·통계 | 443,717 | 44만 행 |
| security_audit | 로그·감사·통계 | 1,693 | 보안 감사 — 법정 보존은 별도 수단 |
| user_session | 실행 상태 | 21,491 | 2.1만 행 로그인 세션 — 복구 시 의미 없음 |
| test_run_step | 시험 결과·점검 | 122,826 | 5.9GB — 전체 용량의 74% |

## 5. 민감 컬럼

export 에 그대로 담으면 안 되는 컬럼이다. 계획서 §3-3 의 omit(칸 빼기) · hash(해시로 바꾸기) · `structure_only`(표 데이터 빼기) 중 하나로 처리한다. 어느 처리를 할지는 스키마 동기화를 실행하는 담당자가 정한다(민감 데이터 담당 — 계획서 §3-3). 종류: **비밀** = 비밀번호·키·토큰(유출 시 바로 악용) · **식별** = 주민번호·계좌번호·생년월일 · **연락처** = 전화·메일·주소·예금주 · **생체·서명** = 얼굴 임베딩·서명 이미지. 거의 모든 테이블에 있는 `ins_ip`·`upd_ip`·`ip`(접속 IP)는 여기서 뺐다 — 개인정보로 볼지는 실행 담당자가 정한다(계획서 §3-3 · §10 결정 1).

| 테이블 | 유형 | 행 | 비밀 | 식별 | 연락처 | 생체·서명 |
|------|------|------:|------|------|------|------|
| ACT_ID_INFO | 조직·사용자·거래처 | 0 | PASSWORD_ |  |  |  |
| ACT_ID_TOKEN | 조직·사용자·거래처 | 0 | TOKEN_VALUE_, TOKEN_DATA_ |  |  |  |
| ACT_ID_USER | 조직·사용자·거래처 | 0 | PWD_ |  | EMAIL_ |  |
| ai_face_template | 조직·사용자·거래처 | 0 |  |  |  | embedding |
| ai_llm_provider | 설정·정책·연결 | 2 | api_key_encrypted |  |  |  |
| ai_personal_contact | 조직·사용자·거래처 | 0 |  |  | email, phone, mobile |  |
| ai_scope_token | 실행 상태 | 0 | token |  |  |  |
| attendance_sync_config | 설정·정책·연결 | 0 | credential_json |  |  |  |
| auth_policy | 설정·정책·연결 | 4 | jwt_secret_key |  |  |  |
| bank_branch | 기준·코드 | 18,292 |  |  | tel_no |  |
| bi_datasource | 설정·정책·연결 | 0 | password_enc |  |  |  |
| business_place | 조직·사용자·거래처 | 9 |  | representative_rrno_enc | email, phone |  |
| ci_deploy_target | 개발·운영 메타 | 0 | credential_key |  |  |  |
| collab_guest | 업무 데이터 | 0 |  |  | email, phone |  |
| collab_guest_session | 실행 상태 | 0 | session_token |  |  |  |
| collab_invitation | 업무 데이터 | 0 | token |  |  |  |
| collab_open_slot | 업무 데이터 | 0 | public_token |  |  |  |
| datasource | 설정·정책·연결 | 4 | db_password |  |  |  |
| dev_cert_store | 개발·운영 메타 | 0 | key_pem_enc |  |  |  |
| doc_integrity | 업무 데이터 | 0 | verify_token |  |  |  |
| doc_render_log | 로그·감사·통계 | 0 | drm_password |  |  |  |
| doc_share_link | 업무 데이터 | 0 | password_hash, share_token |  | audit_email |  |
| doc_template | 메뉴·화면·권한·흐름 정의 | 8 | drm_fixed_password |  |  |  |
| drm_config | 설정·정책·연결 | 1 | api_key |  |  |  |
| e_signature_config | 설정·정책·연결 | 0 | api_key_enc |  |  |  |
| employee | 조직·사용자·거래처 | 33 |  | birth_date | email, phone |  |
| employee_user | 조직·사용자·거래처 | 0 | password_hash |  |  |  |
| etl_datasource | 설정·정책·연결 | 0 | credential_config |  |  |  |
| external_api_key | 설정·정책·연결 | 18 | api_key |  |  |  |
| hmp_user | 조직·사용자·거래처 | 17 | password_hash |  | email, phone |  |
| inspection_signature | 업무 데이터 | 0 |  |  |  | signature_data |
| invitation | 업무 데이터 | 0 | token |  | email |  |
| mail_config | 설정·정책·연결 | 0 | password |  |  |  |
| map_tile_provider | 기준·코드 | 0 | api_key |  |  |  |
| member | 조직·사용자·거래처 | 0 | password_hash |  | email, phone |  |
| mfa_device | 조직·사용자·거래처 | 0 | secret_key |  |  |  |
| mock_kakao_send | 시험 결과·점검 | 4 |  |  | phone_num |  |
| mock_push_send | 시험 결과·점검 | 0 | device_token |  |  |  |
| mock_sms_send | 시험 결과·점검 | 1,266 |  |  | dest_phone |  |
| msg_channel | 설정·정책·연결 | 4 | api_key, api_secret, password |  |  |  |
| msg_history | 로그·감사·통계 | 1,086 | attachment_password |  |  |  |
| oauth2_authorization | 실행 상태 | 0 | access_token, refresh_token |  |  |  |
| oauth2_client | 설정·정책·연결 | 0 | client_secret |  |  |  |
| page_preview_draft | 실행 상태 | 0 | token |  |  |  |
| partner | 조직·사용자·거래처 | 78,543 |  | rrno_enc, representative_rrno_enc | phone, email, representative_address, representative_address_detail, representative_mobile, contact_mobile, contact_email |  |
| partner_bank_account | 조직·사용자·거래처 | 19,983 |  | account_no_enc, account_no_hash | bank_holder_name |  |
| partner_ext | 조직·사용자·거래처 | 78,543 |  | rrno, repr_br_rrno | chg_psn_email |  |
| partner_rrno_archive | 조직·사용자·거래처 | 0 |  | rrno_enc |  |  |
| partner_user | 조직·사용자·거래처 | 0 | password_hash |  | email, phone |  |
| password_history | 조직·사용자·거래처 | 7 | password_hash |  |  |  |
| payroll_sync_config | 설정·정책·연결 | 0 | credential_json |  |  |  |
| scim_provider_config | 설정·정책·연결 | 0 | client_secret_enc |  |  |  |
| site_deploy | 개발·운영 메타 | 0 | deploy_db_password |  |  |  |
| sync_adapter_config | 설정·정책·연결 | 0 | credential_json |  |  |  |
| tenant | 설정·정책·연결 | 6 | license_key |  |  |  |
| test_account | 시험 정의(자산) | 0 | password_enc |  |  |  |
| webhook | 설정·정책·연결 | 0 | secret_key |  |  |  |

민감 테이블 57개(백업·레거시 사본 10개 별도 — 그 유형은 통째로 제외하므로 따로 처리할 것 없음).

## 6. 전체 목록

열: 영역 = 기능 영역 · PK = 기본키 유무(N 이면 export 때 모든 칸 순서로 정렬하고, omit·hash 칸 값을 import 때 되돌려 넣을 수 없음 — 계획서 §3-2·§6-1) · 민감 = §5 해당 · 23302 = 23302 에 같은 테이블이 있음

### 6-1. 기준·코드 (37)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| bank | 기준정보 | 167 | 0 | Y |  | Y |  |
| bank_branch | 기준정보 | 18,292 | 4.1 | Y | Y | Y |  |
| code | 기준정보 | 22,104 | 11.7 | Y |  | Y |  |
| code_attribute_i18n | 기준정보 | 0 | 0 | Y |  | Y |  |
| code_group | 기준정보 | 2,205 | 0.8 | Y |  | Y |  |
| code_group_attribute | 기준정보 | 761 | 0.2 | Y |  | Y |  |
| code_group_attribute_i18n | 기준정보 | 0 | 0 | Y |  | Y |  |
| code_group_i18n | 기준정보 | 8,888 | 2.2 | Y |  | Y |  |
| code_i18n | 기준정보 | 40,652 | 9.5 | Y |  | Y |  |
| country | 기준정보 | 250 | 0.1 | Y |  | Y |  |
| country_i18n | 기준정보 | 500 | 0 | Y |  | Y |  |
| currency | 기준정보 | 155 | 0 | Y |  | Y |  |
| currency_i18n | 기준정보 | 310 | 0 | Y |  | Y |  |
| exchange_rate | 기준정보 | 52,381 | 16.9 | Y |  | Y |  |
| grade_rate | 기준정보 | 0 | 0 | Y |  | Y |  |
| holiday_rule | 기준정보 | 0 | 0 | Y |  | Y |  |
| label | 기준정보 | 410,223 | 109.0 | Y |  | Y | 41만 행 — 버킷 분할 대상 |
| language | 기준정보 | 184 | 0.1 | Y |  | Y |  |
| language_i18n | 기준정보 | 366 | 0 | Y |  | Y |  |
| localized_holiday | 기준정보 | 297 | 0.2 | Y |  | Y |  |
| location | 기준정보 | 0 | 0 | Y |  | Y |  |
| map_tile_provider | 기준정보 | 0 | 0 | Y | Y | Y |  |
| message | 기준정보 | 59,647 | 22.7 | Y |  | Y |  |
| position | 기준정보 | 0 | 0 | Y |  | Y |  |
| position_grade | 기준정보 | 0 | 0 | Y |  | Y |  |
| product | 기준정보 | 0 | 0 | Y |  | Y |  |
| public_std_code | 기준정보 | 0 | 0 | Y |  | Y |  |
| public_std_code_map | 기준정보 | 0 | 0 | Y |  | Y |  |
| std_domain | 기준정보 | 0 | 0 | Y |  | Y |  |
| std_term | 기준정보 | 0 | 0 | Y |  | Y |  |
| std_term_word | 기준정보 | 0 | 0 | Y |  | Y |  |
| std_word | 기준정보 | 0 | 0 | Y |  | Y |  |
| tax_policy | 기준정보 | 0 | 0 | Y |  | Y |  |
| term_standard | 기준정보 | 0 | 0 | Y |  | Y |  |
| territory | 기준정보 | 17 | 0 | Y |  | Y |  |
| budget_item | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| cost_center | 프로젝트관리 | 0 | 0 | Y |  | Y |  |

### 6-2. 설정·정책·연결 (121)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| ai_agent_schedule | AI | 0 | 0 | Y |  | N |  |
| ai_allowed_biz_group | AI | 0 | 0 | Y |  | Y |  |
| ai_allowed_datasource | AI | 0 | 0 | Y |  | Y |  |
| ai_anomaly_rule | AI | 7 | 0 | Y |  | Y |  |
| ai_data_access_policy | AI | 508 | 0.2 | Y |  | Y |  |
| ai_data_scope | AI | 0 | 0 | Y |  | Y |  |
| ai_data_user_access | AI | 0 | 0 | Y |  | Y |  |
| ai_event_routing | AI | 0 | 0 | Y |  | Y |  |
| ai_exclude_column | AI | 0 | 0 | Y |  | Y |  |
| ai_exclude_table | AI | 4 | 0 | Y |  | Y |  |
| ai_external_column_map | AI | 157 | 0.1 | Y |  | Y |  |
| ai_llm_provider | AI | 2 | 0 | Y | Y | Y |  |
| ai_llm_usage_limit | AI | 0 | 0 | Y |  | Y |  |
| ai_model | AI | 0 | 0 | Y |  | Y |  |
| ai_model_deployment | AI | 0 | 0 | Y |  | Y |  |
| ai_model_price | AI | 7 | 0.1 | Y |  | Y |  |
| ai_model_routing | AI | 11 | 0 | Y |  | Y |  |
| ai_model_version | AI | 0 | 0 | Y |  | Y |  |
| ai_pipeline_config | AI | 5 | 0 | Y |  | Y |  |
| ai_project_rule | AI | 0 | 0 | Y |  | Y |  |
| ai_provider_grant | AI | 0 | 0 | Y |  | Y |  |
| ai_quality_rule | AI | 13 | 0 | Y |  | Y |  |
| ai_quota | AI | 1 | 0 | Y |  | Y |  |
| ai_scope_column_map | AI | 0 | 0 | Y |  | Y |  |
| ai_service_purpose_map | AI | 10 | 0 | Y |  | Y |  |
| db_sync_job | 개발·운영 | 0 | 0 | Y |  | N |  |
| db_sync_rule_ver | 개발·운영 | 0 | 0 | Y |  | N |  |
| deployment_module | 개발·운영 | 3 | 0 | Y |  | Y |  |
| deployment_module_feature | 개발·운영 | 147 | 0 | Y |  | Y |  |
| deployment_module_instance | 개발·운영 | 1 | 0 | Y |  | Y |  |
| module_registry | 개발·운영 | 9 | 0 | Y |  | Y |  |
| approval_cancel_policy | 결재 | 39 | 0 | Y |  | Y |  |
| e_signature_config | 결재 | 0 | 0 | Y | Y | Y |  |
| alert_action | 로그·감사 | 0 | 0 | Y |  | N |  |
| alert_rule | 로그·감사 | 0 | 0 | Y |  | Y |  |
| audit_trail_config | 로그·감사 | 2 | 0 | Y |  | Y |  |
| data_classification | 로그·감사 | 0 | 0 | Y |  | Y |  |
| log_appender | 로그·감사 | 0 | 0 | Y |  | Y |  |
| log_config | 로그·감사 | 151 | 0.1 | Y |  | Y |  |
| log_file_config | 로그·감사 | 0 | 0 | Y |  | Y |  |
| log_policy | 로그·감사 | 4 | 0 | Y |  | Y |  |
| privacy_column | 로그·감사 | 15 | 0 | Y |  | Y |  |
| privacy_retention_policy | 로그·감사 | 0 | 0 | Y |  | Y |  |
| records_retention | 로그·감사 | 0 | 0 | Y |  | Y |  |
| retention_policy | 로그·감사 | 0 | 0 | Y |  | Y |  |
| retention_schedule | 로그·감사 | 0 | 0 | Y |  | Y |  |
| auth_adjust_provider | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| auth_policy | 메뉴·권한 | 4 | 0 | Y | Y | Y | JWT 서명키 — 민감 |
| auth_provider | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| drm_config | 문서 | 1 | 0 | Y | Y | Y |  |
| smart_doc_editor_config | 문서 | 0 | 0 | Y |  | Y |  |
| smart_doc_security_policy | 문서 | 0 | 0 | Y |  | Y |  |
| watermark_config | 문서 | 0 | 0 | Y |  | Y |  |
| job | 스케줄러 | 0 | 0 | Y |  | Y |  |
| schedule | 스케줄러 | 0 | 0 | Y |  | Y |  |
| scheduler | 스케줄러 | 42 | 0.1 | Y |  | Y |  |
| data_quality_rule | 시험·품질 | 0 | 0 | Y |  | Y |  |
| pmo_data_quality_rule | 시험·품질 | 0 | 0 | Y |  | Y |  |
| license_item | 업무 공통 | 0 | 0 | Y |  | Y |  |
| process_mining_config | 업무 공통 | 0 | 0 | N |  | Y |  |
| sla_contract | 업무 공통 | 0 | 0 | Y |  | Y |  |
| ticket_approval_policy | 업무 공통 | 0 | 0 | Y |  | Y |  |
| etl_datasource | 연동 | 0 | 0 | Y | Y | Y |  |
| event_subscription | 연동 | 0 | 0 | Y |  | Y |  |
| external_access | 연동 | 0 | 0 | Y |  | Y |  |
| external_access_scope | 연동 | 0 | 0 | Y |  | Y |  |
| external_api_key | 연동 | 18 | 0 | Y | Y | Y |  |
| external_system | 연동 | 26 | 0 | Y |  | Y |  |
| oauth2_client | 연동 | 0 | 0 | Y | Y | Y |  |
| scim_provider_config | 연동 | 0 | 0 | Y | Y | Y |  |
| site_datasource | 연동 | 0 | 0 | Y |  | Y |  |
| site_sync_policy | 연동 | 0 | 0 | Y |  | Y |  |
| sync_adapter_config | 연동 | 0 | 0 | Y | Y | Y |  |
| sync_schedule | 연동 | 0 | 0 | Y |  | Y |  |
| webhook | 연동 | 0 | 0 | Y | Y | Y |  |
| ACT_GE_PROPERTY | 워크플로 엔진 | 8 | 0 | Y |  | Y | Flowable 스키마 버전 — 데이터 필수 |
| attendance_sync_config | 조직·사용자 | 0 | 0 | Y | Y | Y |  |
| payroll_sync_config | 조직·사용자 | 0 | 0 | Y | Y | Y |  |
| allowed_ip | 플랫폼 설정 | 3 | 0 | Y |  | Y |  |
| channel | 플랫폼 설정 | 0 | 0 | Y |  | N |  |
| channel_host | 플랫폼 설정 | 3 | 0 | Y |  | N |  |
| channel_i18n | 플랫폼 설정 | 0 | 0 | Y |  | N |  |
| channel_profile | 플랫폼 설정 | 0 | 0 | Y |  | N |  |
| config | 플랫폼 설정 | 7,286 | 3.8 | Y |  | Y |  |
| config_def | 플랫폼 설정 | 969 | 0.8 | Y |  | Y |  |
| config_item | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| config_preset | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| config_version | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| cors_allowed_origin | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| data_cache_policy | 플랫폼 설정 | 56 | 0 | Y |  | Y |  |
| datasource | 플랫폼 설정 | 4 | 0 | Y | Y | Y | DB 비밀번호 — 민감 |
| debug_policy | 플랫폼 설정 | 4 | 0 | Y |  | Y |  |
| env_config | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| feature_flag | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| feature_flag_override | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| feature_module | 플랫폼 설정 | 73 | 0 | Y |  | Y |  |
| format_policy | 플랫폼 설정 | 1 | 0 | Y |  | Y |  |
| http_cache_policy | 플랫폼 설정 | 43 | 0 | Y |  | Y |  |
| http_policy | 플랫폼 설정 | 4 | 0 | Y |  | Y |  |
| internal_ip | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| network_access_policy | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| platform_service_catalog | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| platform_service_option | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| platform_service_volume | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| rate_limit_policy | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| security_policy | 플랫폼 설정 | 4 | 0 | Y |  | Y |  |
| system | 플랫폼 설정 | 2 | 0 | Y |  | Y |  |
| system_capability | 플랫폼 설정 | 2 | 0.1 | Y |  | Y |  |
| system_i18n | 플랫폼 설정 | 2 | 0 | Y |  | Y |  |
| system_language | 플랫폼 설정 | 3 | 0 | Y |  | Y |  |
| table_audit_config | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| tenant | 플랫폼 설정 | 6 | 0.1 | Y | Y | Y |  |
| tenant_branding | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| tenant_branding_i18n | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| tenant_timezone | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| chat_config | 협업 | 0 | 0 | Y |  | Y |  |
| mail_config | 협업 | 0 | 0 | Y | Y | Y |  |
| msg_channel | 협업 | 4 | 0 | Y | Y | Y |  |
| bi_datasource | 화면·리포트 | 0 | 0 | Y | Y | Y |  |
| bi_schedule | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| page_policy | 화면·리포트 | 4 | 0 | Y |  | Y |  |

### 6-3. 메뉴·화면·권한·흐름 정의 (115)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| ai_agent_procedure | AI | 1 | 0 | Y |  | Y |  |
| ai_agent_profile | AI | 2 | 0 | Y |  | Y |  |
| ai_graph_def | AI | 1 | 0.1 | Y |  | Y |  |
| ai_intent_keyword | AI | 111 | 0.1 | Y |  | Y |  |
| ai_prompt_template | AI | 3 | 0 | Y |  | Y |  |
| ai_tool | AI | 0 | 0 | Y |  | Y |  |
| approval_chain | 결재 | 0 | 0 | Y |  | Y |  |
| approval_form_template | 결재 | 1 | 0 | Y |  | Y |  |
| approval_route_def | 결재 | 0 | 0 | Y |  | Y |  |
| approval_template | 결재 | 0 | 0 | Y |  | Y |  |
| approval_template_line | 결재 | 0 | 0 | Y |  | Y |  |
| abac_attribute_def | 메뉴·권한 | 17 | 0 | Y |  | Y |  |
| access_policy | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| access_policy_target | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| access_rule | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| auth_item_pattern | 메뉴·권한 | 2 | 0 | Y |  | Y |  |
| biz_group | 메뉴·권한 | 103 | 0.1 | Y |  | Y |  |
| biz_module | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| biz_module_contract | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| biz_module_contract_field | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| entity_acl | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| home_service_rule | 메뉴·권한 | 2 | 0 | Y |  | Y |  |
| menu_item | 메뉴·권한 | 0 | 0 | Y |  | N |  |
| permission_tuple | 메뉴·권한 | 5 | 0.1 | Y |  | Y |  |
| program | 메뉴·권한 | 585 | 0.4 | Y |  | Y |  |
| role | 메뉴·권한 | 18 | 0.1 | Y |  | Y |  |
| role_condition | 메뉴·권한 | 2 | 0 | Y |  | Y |  |
| role_i18n | 메뉴·권한 | 12 | 0 | Y |  | Y |  |
| role_service | 메뉴·권한 | 1,293 | 0.5 | Y |  | Y |  |
| row_scope_code | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| service | 메뉴·권한 | 943 | 0.6 | Y |  | Y |  |
| service_access | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| service_api_usage | 메뉴·권한 | 2,749 | 1.7 | Y |  | Y |  |
| service_i18n | 메뉴·권한 | 11,540 | 3.8 | Y |  | Y |  |
| service_visibility | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| sod_rule | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| doc_template | 문서 | 8 | 0.1 | Y | Y | Y |  |
| doc_template_var | 문서 | 0 | 0 | Y |  | Y |  |
| document_category | 문서 | 0 | 0.1 | Y |  | Y |  |
| document_definition | 문서 | 77 | 0.2 | Y |  | Y |  |
| document_lifecycle_stage | 문서 | 0 | 0 | Y |  | Y |  |
| document_meta_def | 문서 | 0 | 0 | Y |  | Y |  |
| smart_doc_template | 문서 | 1 | 0 | Y |  | Y |  |
| smart_doc_type | 문서 | 0 | 0 | Y |  | Y |  |
| QRTZ_BLOB_TRIGGERS | 스케줄러 | 0 | 0 | N |  | Y |  |
| QRTZ_CALENDARS | 스케줄러 | 0 | 0 | Y |  | Y |  |
| QRTZ_CRON_TRIGGERS | 스케줄러 | 16 | 0 | Y |  | Y | Quartz cron 정의 — 재등록 여부 미확인 → 데이터 포함(소량) |
| QRTZ_JOB_DETAILS | 스케줄러 | 16 | 0 | Y |  | Y | Quartz 작업 정의 — 앱이 scheduler 로 재등록하는지 미확인 → 데이터 포함(소량) |
| QRTZ_SIMPLE_TRIGGERS | 스케줄러 | 0 | 0 | Y |  | Y |  |
| QRTZ_SIMPROP_TRIGGERS | 스케줄러 | 0 | 0 | Y |  | Y |  |
| QRTZ_TRIGGERS | 스케줄러 | 16 | 0 | Y |  | Y | Quartz 트리거 정의 — 재등록 여부 미확인 → 데이터 포함(소량) |
| compliance_framework | 업무 공통 | 0 | 0 | Y |  | Y |  |
| extensible_feature | 업무 공통 | 0 | 0 | Y |  | Y |  |
| extension_scope | 업무 공통 | 0 | 0 | Y |  | Y |  |
| numbering_rule | 업무 공통 | 0 | 0 | Y |  | Y |  |
| process_activity | 업무 공통 | 0 | 0 | N |  | Y |  |
| process_def | 업무 공통 | 0 | 0 | Y |  | Y |  |
| process_extension | 업무 공통 | 0 | 0 | Y |  | Y |  |
| process_model | 업무 공통 | 0 | 0 | N |  | Y |  |
| process_step_def | 업무 공통 | 0 | 0 | Y |  | Y |  |
| process_transition | 업무 공통 | 0 | 0 | N |  | Y |  |
| relation_rule | 업무 공통 | 0 | 0 | Y |  | Y |  |
| state_def | 업무 공통 | 0 | 0 | Y |  | Y |  |
| state_machine_def | 업무 공통 | 0 | 0 | Y |  | Y |  |
| ticket_assignee_rule | 업무 공통 | 0 | 0 | Y |  | Y |  |
| transition_def | 업무 공통 | 0 | 0 | Y |  | Y |  |
| workflow_def | 업무 공통 | 0 | 0 | Y |  | Y |  |
| workflow_edge_def | 업무 공통 | 0 | 0 | Y |  | Y |  |
| workflow_node_def | 업무 공통 | 0 | 0 | Y |  | Y |  |
| connector_def | 연동 | 0 | 0 | Y |  | Y |  |
| connector_mapping | 연동 | 0 | 0 | Y |  | Y |  |
| eai_field_mapping | 연동 | 171 | 0.1 | Y |  | Y |  |
| eai_interface | 연동 | 34 | 0.1 | Y |  | Y |  |
| eai_message_schema | 연동 | 0 | 0 | Y |  | Y |  |
| etl_field_mapping | 연동 | 0 | 0 | Y |  | Y |  |
| etl_job | 연동 | 0 | 0 | Y |  | Y |  |
| etl_job_step | 연동 | 0 | 0 | Y |  | Y |  |
| external_api | 연동 | 3 | 0 | Y |  | Y |  |
| sync_field_mapping | 연동 | 0 | 0 | Y |  | Y |  |
| ACT_DMN_DECISION | 워크플로 엔진 | 5 | 0 | Y |  | Y |  |
| ACT_DMN_DEPLOYMENT | 워크플로 엔진 | 5 | 0 | Y |  | Y |  |
| ACT_DMN_DEPLOYMENT_RESOURCE | 워크플로 엔진 | 5 | 0.1 | Y |  | Y |  |
| ACT_GE_BYTEARRAY | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_PROCDEF_INFO | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RE_DEPLOYMENT | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RE_MODEL | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RE_PROCDEF | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| FLW_CHANNEL_DEFINITION | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| FLW_EVENT_DEFINITION | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| FLW_EVENT_DEPLOYMENT | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| FLW_EVENT_RESOURCE | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| breakdown_structure_def | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_template | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| msg_template | 협업 | 21 | 0.1 | Y |  | Y |  |
| bi_dashboard | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| bi_dashboard_def | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| bi_report_def | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| bi_widget | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| custom_component | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| custom_field_def | 화면·리포트 | 61 | 0.1 | Y |  | Y |  |
| custom_field_definition | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| custom_finder | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| custom_snippet | 화면·리포트 | 12 | 0.1 | Y |  | Y |  |
| custom_template | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| custom_widget | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| form_def | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| form_field_def | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| page_extension | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| portal_template | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| portlet_def | 화면·리포트 | 6 | 0 | Y |  | Y |  |
| public_page_def | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| report_def | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| report_widget_def | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| ui_component | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| ui_screen | 화면·리포트 | 0 | 0 | Y |  | Y |  |

### 6-4. 조직·사용자·거래처 (71)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| ai_agent_user_pref | AI | 1 | 0 | Y |  | N |  |
| ai_briefing_subscription | AI | 0 | 0 | Y |  | Y |  |
| ai_contact_group | AI | 0 | 0 | Y |  | N | 휴먼이 연락처 그룹 |
| ai_face_template | AI | 0 | 0 | Y | Y | Y |  |
| ai_personal_contact | AI | 0 | 0 | Y | Y | N | 휴먼이 연락처(내 연락처·팀 공유 연락처) |
| ai_user_memory | AI | 0 | 0 | Y |  | Y |  |
| menu_memo | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| role_delegation | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| role_request | 메뉴·권한 | 0 | 0.1 | Y |  | Y |  |
| role_request_target | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| user_program | 메뉴·권한 | 2 | 0.1 | Y |  | Y |  |
| user_program_seq | 메뉴·권한 | 0 | 0 | Y |  | Y | 사용자 채번 현재값 |
| user_role | 메뉴·권한 | 148 | 0.2 | Y |  | Y |  |
| ACT_ID_BYTEARRAY | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_ID_GROUP | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_ID_INFO | 워크플로 엔진 | 0 | 0 | Y | Y | Y |  |
| ACT_ID_MEMBERSHIP | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_ID_PRIV | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_ID_PRIV_MAPPING | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_ID_PROPERTY | 워크플로 엔진 | 1 | 0 | Y |  | Y |  |
| ACT_ID_TOKEN | 워크플로 엔진 | 0 | 0 | Y | Y | Y |  |
| ACT_ID_USER | 워크플로 엔진 | 0 | 0 | Y | Y | Y |  |
| affiliation | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| business_place | 조직·사용자 | 9 | 0.1 | Y | Y | Y |  |
| business_place_ext | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| career_history | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| company | 조직·사용자 | 9 | 0.1 | Y |  | Y |  |
| company_ext | 조직·사용자 | 9 | 0 | Y |  | Y |  |
| company_group | 조직·사용자 | 1 | 0.1 | Y |  | Y |  |
| company_i18n | 조직·사용자 | 12 | 0 | Y |  | Y |  |
| company_partner | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| company_system | 조직·사용자 | 9 | 0 | Y |  | Y |  |
| dept | 조직·사용자 | 1,930 | 0.9 | Y |  | Y |  |
| employee | 조직·사용자 | 33 | 0.1 | Y | Y | Y |  |
| employee_dept | 조직·사용자 | 5 | 0 | Y |  | Y |  |
| employee_user | 조직·사용자 | 0 | 0 | Y | Y | Y |  |
| favorite | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| favorite_folder | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| hmp_user | 조직·사용자 | 17 | 0.1 | Y | Y | Y |  |
| hmp_user_ext | 조직·사용자 | 5 | 0 | Y |  | Y |  |
| login_alias | 조직·사용자 | 13 | 0.1 | Y |  | Y |  |
| member | 조직·사용자 | 0 | 0 | Y | Y | Y |  |
| member_kyc | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| member_loyalty | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| member_tier | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| mfa_device | 조직·사용자 | 0 | 0 | Y | Y | Y |  |
| org_assignment | 조직·사용자 | 1 | 0.2 | Y |  | Y |  |
| org_member | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| org_profile | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| org_structure | 조직·사용자 | 1 | 0.1 | Y |  | Y |  |
| org_unit | 조직·사용자 | 1,617 | 1.1 | Y |  | Y |  |
| org_unit_i18n | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| org_unit_project_detail | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| org_unit_project_year | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| partner | 조직·사용자 | 78,543 | 50.4 | Y | Y | Y | 7.9만 행 · 주민/사업자번호 암호문 — 민감 |
| partner_bank_account | 조직·사용자 | 19,983 | 18.6 | Y | Y | Y | 계좌번호 암호문·해시 — 민감 |
| partner_ext | 조직·사용자 | 78,543 | 33.6 | Y | Y | Y | 7.9만 행 · 주민번호 평문 컬럼(rrno) — 민감 |
| partner_rrno_archive | 조직·사용자 | 0 | 0 | Y | Y | Y |  |
| partner_user | 조직·사용자 | 0 | 0 | Y | Y | Y |  |
| password_history | 조직·사용자 | 7 | 0 | Y | Y | N |  |
| person_merge_pending | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| user_company | 조직·사용자 | 6 | 0 | Y |  | Y |  |
| user_i18n | 조직·사용자 | 16 | 0 | Y |  | Y |  |
| user_preference | 조직·사용자 | 5 | 0 | Y |  | Y |  |
| user_system | 조직·사용자 | 10 | 0.1 | Y |  | Y |  |
| webauthn_credential | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| stakeholder | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| work_group_member | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| msg_opt_out | 협업 | 0 | 0 | Y |  | Y |  |
| notification_setting | 협업 | 0 | 0 | Y |  | N | 알림 설정 — 사용자별 알림 종류 켜기·끄기(행이 없으면 켜짐) |
| user_dashboard | 화면·리포트 | 0 | 0 | Y |  | Y |  |

### 6-5. 업무 데이터 (157)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| ai_conversation | AI | 0 | 0 | Y |  | Y |  |
| ai_conversation_keep | AI | 0 | 0 | Y |  | N |  |
| ai_conversation_turn | AI | 206 | 0.3 | Y |  | Y |  |
| ai_issue | AI | 53 | 0.2 | Y |  | N |  |
| ai_issue_loop | AI | 49 | 0.2 | Y |  | N |  |
| ai_issue_user | AI | 53 | 0.1 | Y |  | N |  |
| ai_note_task | AI | 0 | 0 | Y |  | N | 휴먼이 할 일(회의록·메모에 딸린 항목) |
| ai_personal_note | AI | 0 | 0 | Y |  | N | 휴먼이 메모·업무 메모·일기·회의록 |
| ai_reading_book | AI | 0 | 0 | Y |  | N |  |
| ai_reminder | AI | 0 | 0 | Y |  | N | 휴먼이 미리 알림(일정·메모) |
| ai_work_assignment | AI | 0 | 0 | Y |  | Y |  |
| board | 게시판 | 4 | 0 | Y |  | Y |  |
| board_comment | 게시판 | 0 | 0 | Y |  | Y |  |
| board_post | 게시판 | 45 | 0.1 | Y |  | Y |  |
| approval | 결재 | 0 | 0.1 | Y |  | Y |  |
| approval_delegate | 결재 | 2 | 0.1 | Y |  | Y |  |
| approval_line | 결재 | 0 | 0 | Y |  | Y |  |
| approval_line_history | 결재 | 0 | 0 | Y |  | Y |  |
| gw_approval | 결재 | 1 | 0.1 | Y |  | Y |  |
| gw_approval_ext | 결재 | 0 | 0 | Y |  | Y |  |
| gw_approval_history | 결재 | 1 | 0.1 | Y |  | Y |  |
| gw_approval_inbox | 결재 | 5 | 0.1 | Y |  | Y |  |
| sign_request | 결재 | 0 | 0 | Y |  | Y |  |
| sign_result | 결재 | 0 | 0 | Y |  | Y |  |
| code_request | 기준정보 | 0 | 0 | Y |  | Y |  |
| pia_item | 로그·감사 | 0 | 0 | Y |  | Y |  |
| access_review_campaign | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| access_review_item | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| doc_annotation | 문서 | 0 | 0 | Y |  | Y |  |
| doc_integrity | 문서 | 0 | 0 | Y | Y | Y |  |
| doc_share_link | 문서 | 0 | 0 | Y | Y | Y |  |
| document | 문서 | 5 | 0.1 | Y |  | Y |  |
| document_activity | 문서 | 13 | 0 | Y |  | N |  |
| document_version | 문서 | 5 | 0.1 | Y |  | Y |  |
| file | 문서 | 2,563 | 2.2 | Y |  | Y | 파일 메타만 — 본문은 디스크(file_path), 별도 백업 필요 |
| file_group | 문서 | 40 | 0.1 | Y |  | Y |  |
| file_upload | 문서 | 2,222 | 0.9 | Y |  | Y | 업로드 묶음 메타 — 본문은 디스크 |
| smart_doc | 문서 | 9 | 0.2 | Y |  | Y |  |
| smart_doc_activity | 문서 | 0 | 0 | Y |  | Y |  |
| smart_doc_block | 문서 | 9 | 0 | Y |  | Y |  |
| smart_doc_comment | 문서 | 0 | 0 | Y |  | Y |  |
| smart_doc_data | 문서 | 24 | 0.1 | Y |  | Y |  |
| smart_doc_ref | 문서 | 0 | 0 | Y |  | N | 문서 연결 — 문서 링크·사람·일정·업무 데이터 멘션·블록 연결선(저장마다 다시 씀) |
| smart_doc_screen_data | 문서 | 0 | 0 | Y |  | Y |  |
| smart_doc_signature | 문서 | 0 | 0 | Y |  | Y |  |
| smart_doc_snapshot | 문서 | 0 | 0 | Y |  | Y |  |
| smart_doc_timestamp | 문서 | 0 | 0 | Y |  | Y |  |
| smart_doc_watch | 문서 | 0 | 0 | Y |  | N | 문서 구독 — 바뀌면 알림(DOC_CHANGED) |
| agreement | 업무 공통 | 0 | 0 | Y |  | Y |  |
| agreement_consent | 업무 공통 | 0 | 0 | Y |  | Y |  |
| cart_item | 업무 공통 | 0 | 0 | Y |  | Y |  |
| commerce_order | 업무 공통 | 0 | 0 | Y |  | Y |  |
| compliance_check | 업무 공통 | 0 | 0 | Y |  | Y |  |
| compliance_evidence | 업무 공통 | 0 | 0 | Y |  | Y |  |
| contract_extension | 업무 공통 | 0 | 0 | Y |  | Y |  |
| domain_extension_data | 업무 공통 | 1,609 | 0.7 | Y |  | Y | 업무 엔티티 확장필드 값 |
| entity_version | 업무 공통 | 324 | 3.6 | Y |  | Y | 엔티티 버전 스냅샷 |
| external_finding | 업무 공통 | 0 | 0 | Y |  | Y |  |
| external_finding_action | 업무 공통 | 0 | 0 | Y |  | Y |  |
| external_review | 업무 공통 | 0 | 0 | Y |  | Y |  |
| incident | 업무 공통 | 0 | 0 | Y |  | Y |  |
| inquiry | 업무 공통 | 0 | 0 | Y |  | Y |  |
| inspection | 업무 공통 | 0 | 0 | Y |  | Y |  |
| inspection_item | 업무 공통 | 0 | 0 | Y |  | Y |  |
| inspection_signature | 업무 공통 | 0 | 0 | Y | Y | Y |  |
| manual | 업무 공통 | 3 | 0 | Y |  | Y |  |
| manual_history | 업무 공통 | 0 | 0 | Y |  | Y |  |
| manual_section | 업무 공통 | 0 | 0 | Y |  | Y |  |
| manual_user_note | 업무 공통 | 0 | 0 | Y |  | Y |  |
| numbering_counter | 업무 공통 | 0 | 0 | Y |  | Y | 채번 현재값 — 시퀀스와 같은 취급, 데이터 필수 |
| order_item | 업무 공통 | 0 | 0 | Y |  | Y |  |
| payment | 업무 공통 | 0 | 0 | Y |  | Y |  |
| procurement_contract | 업무 공통 | 0 | 0 | Y |  | Y |  |
| procurement_delivery | 업무 공통 | 0 | 0 | Y |  | Y |  |
| short_url | 업무 공통 | 0 | 0 | Y |  | Y |  |
| survey | 업무 공통 | 0 | 0 | Y |  | Y |  |
| survey_answer | 업무 공통 | 0 | 0 | Y |  | Y |  |
| survey_option | 업무 공통 | 0 | 0 | Y |  | Y |  |
| survey_question | 업무 공통 | 0 | 0 | Y |  | Y |  |
| survey_response | 업무 공통 | 0 | 0 | Y |  | Y |  |
| ticket | 업무 공통 | 0 | 0 | Y |  | Y |  |
| ticket_history | 업무 공통 | 0 | 0 | Y |  | Y |  |
| warranty | 업무 공통 | 0 | 0 | Y |  | Y |  |
| workflow_instance | 업무 공통 | 0 | 0 | Y |  | Y |  |
| workflow_task | 업무 공통 | 0 | 0 | Y |  | Y |  |
| absence_record | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| leave_request | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| performance_review | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| timesheet | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| training_attendance | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| training_course | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| training_record | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| training_schedule | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| vacation | 조직·사용자 | 0 | 0 | Y |  | Y |  |
| bim_model | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| bim_model_annotation | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| breakdown_node | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| breakdown_node_dep | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| breakdown_tag | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| communication_plan | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| evm_snapshot | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| issue_comment | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| issue_history | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_baseline | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_budget | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_contract | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_document | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_issue | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_milestone | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_notice | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_phase | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_qna | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_report | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_risk | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_service | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_tailoring | 프로젝트관리 | 0 | 0 | Y |  | N |  |
| project_tailoring_item | 프로젝트관리 | 0 | 0 | Y |  | N |  |
| project_task | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_work_group | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| requirement | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| requirement_service | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| resource_plan | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| resource_relation | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| risk_history | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| risk_response | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| wbs | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| wbs_dep | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| user_job | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| collab_calendar | 협업 | 0 | 0 | Y |  | Y |  |
| collab_calendar_event | 협업 | 0 | 0 | Y |  | Y |  |
| collab_conversation | 협업 | 0 | 0 | Y |  | Y |  |
| collab_conversation_anchor | 협업 | 0 | 0 | Y |  | Y |  |
| collab_conversation_participant | 협업 | 0 | 0 | Y |  | Y |  |
| collab_event_attendee | 협업 | 0 | 0 | Y |  | Y |  |
| collab_guest | 협업 | 0 | 0 | Y | Y | Y |  |
| collab_invitation | 협업 | 0 | 0 | Y | Y | Y |  |
| collab_invitation_delivery | 협업 | 0 | 0 | Y |  | Y |  |
| collab_meeting | 협업 | 0 | 0 | Y |  | Y |  |
| collab_message | 협업 | 0 | 0 | Y |  | Y |  |
| collab_message_attachment | 협업 | 0 | 0 | Y |  | Y |  |
| collab_message_interaction | 협업 | 0 | 0 | Y |  | Y |  |
| collab_message_mention | 협업 | 0 | 0 | Y |  | Y |  |
| collab_open_slot | 협업 | 0 | 0 | Y | Y | Y |  |
| collab_resource | 협업 | 0 | 0 | Y |  | Y |  |
| collab_resource_booking | 협업 | 0 | 0 | Y |  | Y |  |
| collab_session | 협업 | 0 | 0 | Y |  | Y |  |
| collab_session_artifact | 협업 | 0 | 0 | Y |  | Y |  |
| collab_session_event | 협업 | 0 | 0 | Y |  | Y |  |
| collab_session_participant | 협업 | 0 | 0 | Y |  | Y |  |
| invitation | 협업 | 0 | 0 | Y | Y | Y |  |
| meeting | 협업 | 0 | 0 | Y |  | Y |  |
| meeting_action_item | 협업 | 0 | 0 | Y |  | Y |  |
| meeting_attendee | 협업 | 0 | 0 | Y |  | Y |  |
| meeting_minute | 협업 | 0 | 0 | Y |  | Y |  |
| notification | 협업 | 2,323 | 1.9 | Y |  | Y |  |
| form_data | 화면·리포트 | 0 | 0 | Y |  | Y |  |

### 6-6. 지식·파생 (21)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| ai_briefing_item | AI | 0 | 0 | Y |  | Y |  |
| ai_chat_summary | AI | 0 | 0 | Y |  | Y |  |
| ai_coding_reference | AI | 0 | 0 | Y |  | Y |  |
| ai_column_value | AI | 3,184 | 3.1 | Y |  | Y |  |
| ai_document | AI | 0 | 0 | Y |  | Y |  |
| ai_document_chunk | AI | 0 | 0 | Y |  | Y |  |
| ai_improvement_proposal | AI | 0 | 0 | Y |  | Y |  |
| ai_schema_context | AI | 1,420 | 1.3 | Y |  | Y |  |
| ai_table_relation | AI | 2,681 | 3.8 | Y |  | Y |  |
| ai_training_dataset | AI | 0 | 0 | Y |  | Y |  |
| converter_knowledge | AI | 0 | 0 | Y |  | Y |  |
| crud_matrix | 개발·운영 | 12,229 | 7.6 | Y |  | Y | 소스 분석 결과(재생성 가능) |
| data_lineage | 로그·감사 | 0 | 0 | Y |  | Y |  |
| auth_matrix_result | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| knowledge_article | 업무 공통 | 0 | 0 | Y |  | Y |  |
| knowledge_category | 업무 공통 | 0 | 0 | Y |  | Y |  |
| lessons_learned | 업무 공통 | 0 | 0 | Y |  | Y |  |
| manual_screen_fp | 업무 공통 | 51 | 0.6 | Y |  | Y |  |
| manual_stale | 업무 공통 | 0 | 0 | Y |  | Y |  |
| process_mining_result | 업무 공통 | 0 | 0 | Y |  | Y |  |
| search_index | 업무 공통 | 0 | 0 | Y |  | Y |  |

### 6-7. 개발·운영 메타 (61)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| ci_deploy_target | 개발·운영 | 0 | 0 | Y | Y | Y |  |
| ci_execution | 개발·운영 | 0 | 0 | Y |  | Y |  |
| ci_pipeline | 개발·운영 | 0 | 0 | Y |  | Y |  |
| ci_stage | 개발·운영 | 0 | 0 | Y |  | Y |  |
| ci_stage_execution | 개발·운영 | 0 | 0 | Y |  | Y |  |
| codegen_history | 개발·운영 | 0 | 0 | Y |  | Y |  |
| conversion_rule | 개발·운영 | 33 | 0.1 | Y |  | Y |  |
| db_diagram | 개발·운영 | 0 | 0 | Y |  | Y |  |
| db_table_design | 개발·운영 | 0 | 0 | Y |  | Y |  |
| db_table_design_history | 개발·운영 | 0 | 0 | Y |  | Y |  |
| ddl_change_request | 개발·운영 | 0 | 0 | Y |  | Y |  |
| ddl_change_request_item | 개발·운영 | 0 | 0 | Y |  | Y |  |
| deployment_record | 개발·운영 | 0 | 0 | Y |  | Y |  |
| dev_cert_issued | 개발·운영 | 0 | 0 | Y |  | Y |  |
| dev_cert_store | 개발·운영 | 0 | 0 | Y | Y | Y |  |
| dev_module_override | 개발·운영 | 0 | 0 | Y |  | Y |  |
| dev_prj_appr_req | 개발·운영 | 0 | 0 | Y |  | Y |  |
| dev_prj_appr_step | 개발·운영 | 0 | 0 | Y |  | Y |  |
| dev_prj_member | 개발·운영 | 0 | 0 | Y |  | Y |  |
| dp_change_mark | 개발·운영 | 0 | 0 | Y |  | N |  |
| dp_module_stage | 개발·운영 | 0 | 0 | Y |  | N |  |
| dp_req_trace | 개발·운영 | 0 | 0 | Y |  | N |  |
| dp_rule_source | 개발·운영 | 6 | 0 | Y |  | N |  |
| dp_run_report | 개발·운영 | 0 | 0 | Y |  | N |  |
| dp_run_review | 개발·운영 | 0 | 0 | Y |  | N |  |
| dp_track_unit | 개발·운영 | 0 | 0 | Y |  | N |  |
| dual1 | 개발·운영 | 1 | 0 | N |  | Y | Oracle DUAL 호환용 1행 |
| erp_atfl_file_map | 개발·운영 | 587 | 0.3 | Y |  | Y |  |
| erp_atfl_migration_map | 개발·운영 | 501 | 0.2 | Y |  | Y |  |
| hotfix | 개발·운영 | 0 | 0 | Y |  | Y |  |
| hotfix_file | 개발·운영 | 0 | 0 | Y |  | Y |  |
| marketplace_install | 개발·운영 | 0 | 0 | Y |  | Y |  |
| marketplace_package | 개발·운영 | 0 | 0 | Y |  | Y |  |
| marketplace_review | 개발·운영 | 0 | 0 | Y |  | Y |  |
| migration_common_map | 개발·운영 | 0 | 0 | Y |  | Y |  |
| migration_file | 개발·운영 | 0 | 0 | Y |  | Y |  |
| migration_mapping | 개발·운영 | 0 | 0 | Y |  | Y |  |
| migration_project | 개발·운영 | 0 | 0 | Y |  | Y |  |
| migration_system_profile | 개발·운영 | 0 | 0 | Y |  | Y |  |
| schema_migration | 개발·운영 | 34 | 0 | Y |  | Y | 스키마 마이그레이션 이력 — 데이터 필수 |
| screen_design_doc | 개발·운영 | 0 | 0 | Y |  | N |  |
| upgrade_history | 개발·운영 | 0 | 0 | Y |  | Y | 업그레이드 이력 — 데이터 필수 |
| work_basis | 개발·운영 | 0 | 0 | Y |  | Y |  |
| work_basis_common_decision | 개발·운영 | 0 | 0 | Y |  | N |  |
| work_basis_directive | 개발·운영 | 0 | 0 | Y |  | Y |  |
| work_basis_trace | 개발·운영 | 0 | 0 | Y |  | Y |  |
| self_diag_sp_policy | 시험·품질 | 0 | 0 | Y |  | N |  |
| self_repair_case | 시험·품질 | 0 | 0 | Y |  | N |  |
| self_repair_rule | 시험·품질 | 11 | 0 | Y |  | N |  |
| api_playground_request | 연동 | 0 | 0 | Y |  | Y |  |
| api_playground_scenario | 연동 | 0 | 0 | Y |  | Y |  |
| rpa_bot_def | 연동 | 0 | 0 | Y |  | Y |  |
| site_deploy | 연동 | 0 | 0 | Y | Y | Y |  |
| change_request | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| change_request_impact | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| deliverable_template | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| go_live_checklist | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| release_item | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| release_plan | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| ui_screen_snapshot | 화면·리포트 | 0 | 0 | Y |  | Y |  |
| ui_server_source | 화면·리포트 | 0 | 0 | Y |  | Y |  |

### 6-8. 시험 정의(자산) (26)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| ai_eval_case | AI | 0 | 0 | Y |  | Y |  |
| ai_eval_set | AI | 0 | 0 | Y |  | Y |  |
| dcs_case | 시험·품질 | 43 | 0.1 | Y |  | Y |  |
| dcs_table | 시험·품질 | 4 | 0 | Y |  | Y |  |
| dcs_table_version | 시험·품질 | 5 | 0.1 | Y |  | Y |  |
| perf_test_scenario | 시험·품질 | 0 | 0 | Y |  | Y |  |
| quality_audit_schedule | 시험·품질 | 0 | 0 | Y |  | Y |  |
| self_monitor_check | 시험·품질 | 19 | 0 | Y |  | Y |  |
| test_account | 시험·품질 | 0 | 0 | Y | Y | Y |  |
| test_baseline | 시험·품질 | 0 | 0 | Y |  | Y |  |
| test_case_template | 시험·품질 | 94 | 0.1 | Y |  | Y |  |
| test_check_item | 시험·품질 | 0 | 0 | Y |  | Y |  |
| test_data_preset | 시험·품질 | 0 | 0 | Y |  | Y |  |
| test_dataset | 시험·품질 | 489 | 0.3 | Y |  | Y |  |
| test_environment | 시험·품질 | 1 | 0 | Y |  | Y |  |
| test_legacy_map | 시험·품질 | 0 | 0 | Y |  | Y |  |
| test_plan | 시험·품질 | 0 | 0 | Y |  | Y |  |
| test_query | 시험·품질 | 53 | 0.2 | Y |  | Y |  |
| test_scenario | 시험·품질 | 3,843 | 5.9 | Y |  | Y |  |
| test_scenario_target | 시험·품질 | 12,241 | 4.0 | Y |  | Y |  |
| test_service_item | 시험·품질 | 0 | 0 | Y |  | Y |  |
| test_step | 시험·품질 | 18,991 | 10.8 | Y |  | Y |  |
| test_suite | 시험·품질 | 2 | 0.1 | Y |  | Y |  |
| test_suite_item | 시험·품질 | 1,493 | 0.6 | Y |  | Y |  |
| test_target | 시험·품질 | 18,849 | 21.4 | Y |  | Y |  |
| test_target_link | 시험·품질 | 23,523 | 9.8 | Y |  | Y |  |

### 6-9. 로그·감사·통계 (76)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| ai_agent_feedback | AI | 0 | 0 | Y |  | Y |  |
| ai_agent_transcript | AI | 12 | 0.1 | Y |  | Y |  |
| ai_anomaly_log | AI | 0 | 0 | Y |  | Y |  |
| ai_audit_log | AI | 90,209 | 233.2 | Y |  | Y |  |
| ai_coding_feedback | AI | 0 | 0 | Y |  | Y |  |
| ai_face_sighting | AI | 0 | 0 | Y |  | Y |  |
| ai_gateway_log | AI | 58,894 | 43.7 | Y |  | Y |  |
| ai_llm_usage | AI | 111 | 0.1 | Y |  | Y |  |
| ai_query_feedback | AI | 0 | 0 | Y |  | Y |  |
| ai_query_log | AI | 0 | 0 | Y |  | Y |  |
| ai_tool_log | AI | 1,163 | 1.7 | Y |  | Y |  |
| ai_training_log | AI | 0 | 0 | Y |  | Y |  |
| ddl_execution_log | 개발·운영 | 34 | 3.0 | Y |  | Y |  |
| dp_module_stage_log | 개발·운영 | 0 | 0 | Y |  | N |  |
| dp_track_stage_log | 개발·운영 | 0 | 0 | Y |  | N |  |
| migration_execution | 개발·운영 | 0 | 0 | Y |  | Y |  |
| alert_log | 로그·감사 | 0 | 0 | Y |  | Y |  |
| audit_trail | 로그·감사 | 0 | 0 | Y |  | Y |  |
| authz_decision_log | 로그·감사 | 0 | 0 | Y |  | Y |  |
| event_log | 로그·감사 | 0 | 0 | Y |  | Y |  |
| log_error | 로그·감사 | 698 | 30.2 | Y |  | Y |  |
| log_error_summary | 로그·감사 | 84 | 0.1 | Y |  | Y |  |
| log_file_download | 로그·감사 | 0 | 0 | Y |  | Y |  |
| log_login | 로그·감사 | 26,257 | 8.8 | Y |  | Y |  |
| log_login_summary | 로그·감사 | 29 | 0.1 | Y |  | Y |  |
| log_page | 로그·감사 | 37,689 | 7.3 | Y |  | Y |  |
| log_page_summary | 로그·감사 | 4,142 | 1.6 | Y |  | Y |  |
| log_privacy | 로그·감사 | 51,871 | 239.2 | Y |  | Y | 개인정보 접속기록 — 법정 보존은 .bak 등 별도 수단 |
| log_privacy_summary | 로그·감사 | 577 | 0.4 | Y |  | Y |  |
| log_role | 로그·감사 | 171 | 0.1 | Y |  | Y |  |
| log_role_grant | 로그·감사 | 178 | 0.1 | Y |  | Y |  |
| log_role_service | 로그·감사 | 709 | 0.2 | Y |  | Y |  |
| log_service | 로그·감사 | 1,030,531 | 544.9 | Y |  | Y | 103만 행 |
| log_service_summary | 로그·감사 | 14,748 | 7.6 | Y |  | Y |  |
| log_speed_summary | 로그·감사 | 6,027 | 1.0 | Y |  | Y |  |
| metric_snapshot | 로그·감사 | 21,144 | 14.3 | Y |  | Y |  |
| privacy_purge_log | 로그·감사 | 0 | 0 | Y |  | Y |  |
| security_audit | 로그·감사 | 1,693 | 1.0 | Y |  | Y | 보안 감사 — 법정 보존은 별도 수단 |
| service_call_log | 로그·감사 | 6,345 | 30.1 | Y |  | Y |  |
| role_expiry_notice | 메뉴·권한 | 0 | 0 | Y |  | Y |  |
| doc_render_log | 문서 | 0 | 0 | Y | Y | Y |  |
| scheduler_history | 스케줄러 | 443,717 | 182.0 | Y |  | Y | 44만 행 |
| self_repair_action_log | 시험·품질 | 0 | 0 | Y |  | N |  |
| process_event_log | 업무 공통 | 0 | 0 | N |  | Y |  |
| process_execution_log | 업무 공통 | 0 | 0 | Y |  | Y |  |
| process_history | 업무 공통 | 0 | 0 | Y |  | Y |  |
| sla_measurement | 업무 공통 | 0 | 0 | Y |  | Y |  |
| api_playground_history | 연동 | 0 | 0 | Y |  | Y |  |
| connector_sync_log | 연동 | 0 | 0 | Y |  | Y |  |
| etl_job_log | 연동 | 0 | 0 | Y |  | Y |  |
| etl_step_log | 연동 | 0 | 0 | Y |  | Y |  |
| external_api_log | 연동 | 0 | 0 | Y |  | Y |  |
| rpa_bot_log | 연동 | 0 | 0 | Y |  | Y |  |
| sync_log | 연동 | 0 | 0 | N |  | Y |  |
| webhook_log | 연동 | 0 | 0 | Y |  | Y |  |
| ACT_DMN_HI_DECISION_EXECUTION | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_EVT_LOG | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_HI_ACTINST | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_HI_ATTACHMENT | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_HI_COMMENT | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_HI_DETAIL | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_HI_ENTITYLINK | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_HI_IDENTITYLINK | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_HI_PROCINST | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_HI_TASKINST | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_HI_TSK_LOG | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_HI_VARINST | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| partner_field_change_history | 조직·사용자 | 24 | 0.1 | Y |  | Y |  |
| deliverable_log | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_change_log | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| project_tailoring_log | 프로젝트관리 | 0 | 0 | Y |  | N |  |
| requirement_change_log | 프로젝트관리 | 0 | 0 | Y |  | Y |  |
| config_history | 플랫폼 설정 | 3 | 0 | Y |  | Y |  |
| feature_flag_audit | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| signed_write_log | 플랫폼 설정 | 1,027 | 0.7 | Y |  | Y |  |
| msg_history | 협업 | 1,086 | 0.8 | Y | Y | Y |  |

### 6-10. 실행 상태 (60)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| ai_agent_procedure_run | AI | 0 | 0 | Y |  | Y |  |
| ai_agent_task | AI | 6 | 0.1 | Y |  | Y |  |
| ai_agent_task_step | AI | 0 | 0 | Y |  | Y |  |
| ai_change_entry | AI | 0 | 0 | Y |  | Y |  |
| ai_change_job | AI | 8 | 0.1 | Y |  | Y |  |
| ai_change_lob | AI | 0 | 0 | Y |  | Y |  |
| ai_graph_checkpoint | AI | 0 | 0 | Y |  | Y |  |
| ai_graph_run | AI | 0 | 0 | Y |  | Y |  |
| ai_index_status | AI | 0 | 0 | Y |  | Y |  |
| ai_media_job | AI | 0 | 0 | Y |  | N |  |
| ai_scope_stamp | AI | 0 | 0 | Y |  | Y |  |
| ai_scope_token | AI | 0 | 0 | Y | Y | Y |  |
| ai_tool_approval | AI | 4 | 0 | Y |  | Y |  |
| ai_training_job | AI | 0 | 0 | Y |  | Y |  |
| db_sync_change | 개발·운영 | 0 | 0 | Y |  | N |  |
| db_sync_row_state | 개발·운영 | 0 | 0 | Y |  | N |  |
| db_sync_run | 개발·운영 | 0 | 0 | Y |  | N |  |
| db_sync_run_row | 개발·운영 | 0 | 0 | Y |  | N |  |
| db_table_design_checkout | 개발·운영 | 0 | 0 | Y |  | Y |  |
| module_circuit_breaker | 개발·운영 | 0 | 0 | Y |  | Y |  |
| gw_approval_callback | 결재 | 0 | 0 | Y |  | Y |  |
| document_checkout | 문서 | 0 | 0 | Y |  | Y |  |
| document_edit_lock | 문서 | 0 | 0 | Y |  | N |  |
| QRTZ_FIRED_TRIGGERS | 스케줄러 | 1 | 0 | Y |  | Y |  |
| QRTZ_LOCKS | 스케줄러 | 4 | 0 | Y |  | Y |  |
| QRTZ_PAUSED_TRIGGER_GRPS | 스케줄러 | 0 | 0 | Y |  | Y |  |
| QRTZ_SCHEDULER_STATE | 스케줄러 | 2 | 0 | Y |  | Y |  |
| shedlock | 스케줄러 | 0 | 0 | Y |  | Y |  |
| excel_job | 업무 공통 | 0 | 0 | Y |  | Y |  |
| excel_staging | 업무 공통 | 0 | 0 | Y |  | Y |  |
| dead_letter | 연동 | 0 | 0 | Y |  | Y |  |
| eai_dead_letter | 연동 | 0 | 0 | Y |  | Y |  |
| eai_transaction | 연동 | 0 | 0 | Y |  | Y |  |
| oauth2_authorization | 연동 | 0 | 0 | Y | Y | Y |  |
| site_outbox | 연동 | 0 | 0 | Y |  | Y |  |
| site_sync_conflict_queue | 연동 | 0 | 0 | Y |  | Y |  |
| site_sync_job | 연동 | 0 | 0 | Y |  | Y |  |
| ACT_RU_ACTINST | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_DEADLETTER_JOB | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_ENTITYLINK | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_EVENT_SUBSCR | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_EXECUTION | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_EXTERNAL_JOB | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_HISTORY_JOB | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_IDENTITYLINK | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_JOB | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_SUSPENDED_JOB | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_TASK | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_TIMER_JOB | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| ACT_RU_VARIABLE | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| FLW_RU_BATCH | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| FLW_RU_BATCH_PART | 워크플로 엔진 | 0 | 0 | Y |  | Y |  |
| user_session | 조직·사용자 | 21,491 | 15.5 | Y |  | Y | 2.1만 행 로그인 세션 — 복구 시 의미 없음 |
| sso_used_jti | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| user_job_output | 플랫폼 설정 | 0 | 0 | Y |  | Y |  |
| collab_guest_session | 협업 | 0 | 0 | Y | Y | Y |  |
| collab_idempotency_key | 협업 | 0 | 0 | Y |  | Y |  |
| collab_inquiry_state | 협업 | 0 | 0 | Y |  | Y |  |
| collab_push_subscription | 협업 | 0 | 0 | Y |  | Y |  |
| page_preview_draft | 화면·리포트 | 0 | 0 | Y | Y | N |  |

### 6-11. 시험 결과·점검 (28)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| ai_eval_case_result | AI | 0 | 0 | Y |  | Y |  |
| ai_quality_test_log | AI | 0 | 0 | Y |  | Y |  |
| data_quality_result | 시험·품질 | 0 | 0 | Y |  | Y |  |
| dcs_eval_log | 시험·품질 | 0 | 0 | Y |  | Y |  |
| perf_test_execution | 시험·품질 | 0 | 0 | Y |  | Y |  |
| pmo_test_result | 시험·품질 | 0 | 0 | Y |  | Y |  |
| quality_audit_finding | 시험·품질 | 0 | 0 | Y |  | Y |  |
| quality_audit_run | 시험·품질 | 0 | 0 | Y |  | Y |  |
| quality_performance | 시험·품질 | 0 | 0 | Y |  | Y |  |
| self_diag_result | 시험·품질 | 0 | 0 | Y |  | N |  |
| self_diag_run | 시험·품질 | 0 | 0 | Y |  | N |  |
| self_monitor_finding | 시험·품질 | 595 | 0.8 | Y |  | Y |  |
| std_validation_result | 시험·품질 | 0 | 0 | Y |  | Y |  |
| test_approval_event | 시험·품질 | 10,891 | 6.0 | Y |  | Y |  |
| test_created_row | 시험·품질 | 65 | 0.1 | Y |  | Y |  |
| test_data_snapshot | 시험·품질 | 0 | 0 | Y |  | Y |  |
| test_evidence | 시험·품질 | 73,555 | 35.6 | Y |  | Y |  |
| test_execution | 시험·품질 | 0 | 0.1 | Y |  | Y |  |
| test_finding | 시험·품질 | 3,253 | 4.8 | Y |  | Y |  |
| test_finding_case | 시험·품질 | 12,018 | 3.8 | Y |  | Y |  |
| test_gen_request | 시험·품질 | 0 | 0 | Y |  | Y |  |
| test_result | 시험·품질 | 0 | 0 | Y |  | Y |  |
| test_run | 시험·품질 | 182 | 0.2 | Y |  | Y |  |
| test_run_case | 시험·품질 | 66,525 | 39.9 | Y |  | Y |  |
| test_run_step | 시험·품질 | 122,826 | 5,876.7 | Y |  | Y | 5.9GB — 전체 용량의 74% |
| mock_kakao_send | 협업 | 4 | 0 | Y | Y | Y |  |
| mock_push_send | 협업 | 0 | 0 | Y | Y | Y |  |
| mock_sms_send | 협업 | 1,266 | 0.5 | Y | Y | Y |  |

### 6-12. 백업·레거시 (178)

| 테이블 | 영역 | 행 | MB | PK | 민감 | 23302 | 비고 |
|------|------|------:|------:|:--:|:--:|:--:|------|
| _bak_acctdel_20261112_hmp_user | 백업 | 2 | 0 | N | Y | Y |  |
| _bak_acctdel_20261112_org_assignment | 백업 | 2 | 0.1 | N |  | Y |  |
| _bak_acctdel_20261112_user_company | 백업 | 2 | 0 | N |  | Y |  |
| _bak_acctdel_20261112_user_i18n | 백업 | 2 | 0 | N |  | Y |  |
| _bak_acctdel_20261112_user_preference | 백업 | 2 | 0 | N |  | Y |  |
| _bak_acctdel_20261112_user_role | 백업 | 3 | 0 | N |  | Y |  |
| _bak_acctdel_20261112_user_session | 백업 | 187 | 0.1 | N |  | Y |  |
| _bak_acctdel_20261112_user_system | 백업 | 2 | 0 | N |  | Y |  |
| _bak_authterm2_20261120 | 백업 | 8 | 0 | N |  | Y |  |
| _bak_authterm_20261120 | 백업 | 89 | 0 | N |  | Y |  |
| _bak_bizmod_20261123_program | 백업 | 195 | 0 | Y |  | Y |  |
| _bak_ca39_coa0502_program_20261123 | 백업 | 1 | 0 | N |  | Y |  |
| _bak_ca39_cob07_program_20261123 | 백업 | 2 | 0 | N |  | Y |  |
| _bak_ca39_cob07_service_20261123 | 백업 | 1 | 0.1 | N |  | Y |  |
| _bak_ca39_cog01_service_20261123 | 백업 | 1 | 0.1 | N |  | Y |  |
| _bak_ca39_coy10_role_service_20261123 | 백업 | 0 | 0 | N |  | Y |  |
| _bak_ca39_coz81_config_20261123 | 백업 | 4 | 0 | N |  | Y |  |
| _bak_ca39_coz81_program_20261123 | 백업 | 1 | 0 | N |  | Y |  |
| _bak_casis50_dept | 백업 | 431 | 0.1 | N |  | Y |  |
| _bak_casis50_employee | 백업 | 25 | 0 | N | Y | Y |  |
| _bak_casis50_employee_dept | 백업 | 1 | 0 | N |  | Y |  |
| _bak_casis50_role_service | 백업 | 70 | 0 | N |  | Y |  |
| _bak_casis50_service | 백업 | 826 | 0.1 | N |  | Y |  |
| _bak_casis50_user_preference | 백업 | 1 | 0 | N |  | Y |  |
| _bak_casis50_user_role | 백업 | 14 | 0 | N |  | Y |  |
| _bak_clean2_affiliation_20261124 | 백업 | 0 | 0 | N |  | Y |  |
| _bak_clean2_hmp_user_20261124 | 백업 | 66 | 0 | N | Y | Y |  |
| _bak_clean2_org_assignment_20261124 | 백업 | 109 | 0.1 | N |  | Y |  |
| _bak_clean2_partner_user_20261124 | 백업 | 0 | 0 | N | Y | Y |  |
| _bak_clean2_program_20261124 | 백업 | 122 | 0 | N |  | Y |  |
| _bak_clean2_role_20261124 | 백업 | 65 | 0 | N |  | Y |  |
| _bak_clean2_role_service_20261124 | 백업 | 4,478 | 0.9 | N |  | Y |  |
| _bak_clean2_service_20261124 | 백업 | 149 | 0.1 | N |  | Y |  |
| _bak_clean2_user_role_20261124 | 백업 | 148 | 0.1 | N |  | Y |  |
| _bak_cln_role_20261124 | 백업 | 41 | 0 | N |  | Y |  |
| _bak_cln_role_condition_20261124 | 백업 | 5 | 0 | N |  | Y |  |
| _bak_cln_role_delegation_20261124 | 백업 | 0 | 0 | N |  | Y |  |
| _bak_cln_role_i18n_20261124 | 백업 | 6 | 0 | N |  | Y |  |
| _bak_cln_role_service_20261124 | 백업 | 16 | 0 | N |  | Y |  |
| _bak_cln_user_role_20261124 | 백업 | 22 | 0 | N |  | Y |  |
| _bak_cm_std_label_i18n | 백업 | 198 | 0 | N |  | Y |  |
| _bak_co75_program | 백업 | 59 | 0 | N |  | Y |  |
| _bak_co75_role_service | 백업 | 101 | 0 | N |  | Y |  |
| _bak_co75_service | 백업 | 69 | 0.1 | N |  | Y |  |
| _bak_co75_service_api_usage | 백업 | 301 | 0.1 | N |  | Y |  |
| _bak_co75_service_i18n | 백업 | 298 | 0.1 | N |  | Y |  |
| _bak_co77_label | 백업 | 660 | 0.1 | N |  | Y |  |
| _bak_co77_message | 백업 | 0 | 0 | N |  | Y |  |
| _bak_co77_service_i18n | 백업 | 10 | 0 | N |  | Y |  |
| _bak_co77b_service_i18n | 백업 | 489 | 0.1 | N |  | Y |  |
| _bak_co77c_service_i18n | 백업 | 21 | 0 | N |  | Y |  |
| _bak_co78_cfgorg3 | 백업 | 3 | 0 | N |  | Y |  |
| _bak_co78_i18nfill | 백업 | 353,689 | 39.9 | N |  | Y |  |
| _bak_co78_label | 백업 | 15,103 | 2.2 | N |  | Y |  |
| _bak_co78_svci18n | 백업 | 22 | 0 | N |  | Y |  |
| _bak_co78b_label | 백업 | 20 | 0.1 | N |  | Y |  |
| _bak_co79_service | 백업 | 3 | 0 | N |  | Y |  |
| _bak_co81_program | 백업 | 6 | 0 | N |  | Y |  |
| _bak_cod_term_20261123 | 백업 | 3 | 0 | N |  | Y |  |
| _bak_config_mcpurl_20261123 | 백업 | 5 | 0 | N |  | Y |  |
| _bak_corpdel_20261113_program | 백업 | 1 | 0 | N |  | Y |  |
| _bak_corpdel_20261113_role_service | 백업 | 0 | 0 | N |  | Y |  |
| _bak_corpdel_20261113_service | 백업 | 1 | 0.1 | N |  | Y |  |
| _bak_corpdel_20261113_service_i18n | 백업 | 0 | 0 | N |  | Y |  |
| _bak_cscommon_new_role_20261124 | 백업 | 1 | 0 | N |  | Y |  |
| _bak_cscommon_new_role_condition_20261124 | 백업 | 0 | 0 | N |  | Y |  |
| _bak_cscommon_new_role_delegation_20261124 | 백업 | 0 | 0 | N |  | Y |  |
| _bak_cscommon_new_role_i18n_20261124 | 백업 | 0 | 0 | N |  | Y |  |
| _bak_cscommon_new_role_service_20261124 | 백업 | 46 | 0 | N |  | Y |  |
| _bak_cscommon_new_user_role_20261124 | 백업 | 0 | 0 | N |  | Y |  |
| _bak_hmp_user_ptnr_20261124 | 백업 | 19 | 0 | N | Y | Y |  |
| _bak_m2_1122_config | 백업 | 3,796 | 1.2 | N |  | Y |  |
| _bak_m2_1122_config_def | 백업 | 548 | 0.3 | N |  | Y |  |
| _bak_m2_1122_label | 백업 | 323,855 | 54.3 | N |  | Y |  |
| _bak_m2_1122_service | 백업 | 1,045 | 0.4 | N |  | Y |  |
| _bak_m2_1122_service_i18n | 백업 | 10,222 | 1.9 | N |  | Y |  |
| _bak_pgm_cschkmng_20261123 | 백업 | 1 | 0 | N |  | Y |  |
| _bak_quota_warn_20261120 | 백업 | 1 | 0 | N |  | Y |  |
| _bak_ro_del_role_20261124 | 백업 | 12 | 0 | N |  | Y |  |
| _bak_ro_del_role_condition_20261124 | 백업 | 0 | 0 | N |  | Y |  |
| _bak_ro_del_role_delegation_20261124 | 백업 | 0 | 0 | N |  | Y |  |
| _bak_ro_del_role_i18n_20261124 | 백업 | 102 | 0 | N |  | Y |  |
| _bak_ro_del_role_service_20261124 | 백업 | 1,573 | 0.3 | N |  | Y |  |
| _bak_ro_del_user_role_20261124 | 백업 | 15 | 0 | N |  | Y |  |
| _bak_role_20261124_align | 백업 | 42 | 0 | N |  | Y |  |
| _bak_role_20261124b | 백업 | 26 | 0 | N |  | Y |  |
| _bak_role_condition_20261124_align | 백업 | 20 | 0 | N |  | Y |  |
| _bak_role_condition_20261124b | 백업 | 2 | 0 | N |  | Y |  |
| _bak_role_grpfix_20261124 | 백업 | 6 | 0 | N |  | Y |  |
| _bak_role_hg_sg_20261124 | 백업 | 2 | 0 | N |  | Y |  |
| _bak_role_i18n_devpmo_20261124 | 백업 | 88 | 0 | N |  | Y |  |
| _bak_role_service_20261124 | 백업 | 1,984 | 0.4 | N |  | Y |  |
| _bak_role_service_20261124_align | 백업 | 2,014 | 0.4 | N |  | Y |  |
| _bak_role_service_20261124b | 백업 | 1,986 | 0.4 | N |  | Y |  |
| _bak_role_service_devpmo_20261124 | 백업 | 176 | 0.1 | N |  | Y |  |
| _bak_role_service_hg_sg_20261124 | 백업 | 7 | 0 | N |  | Y |  |
| _bak_security_policy_pwrule_20261124 | 백업 | 4 | 0 | N |  | Y |  |
| _bak_service_pmenu_20261124 | 백업 | 1,037 | 0.4 | N |  | Y |  |
| _bak_tenant_mig_20261029_del_hmp_user | 백업 | 756 | 0.3 | N | Y | Y |  |
| _bak_tenant_mig_20261029_del_hmp_user_ext | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_del_log_login | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_del_log_role_grant | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_del_log_service | 백업 | 0 | 0.1 | N |  | Y |  |
| _bak_tenant_mig_20261029_del_security_audit | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_del_user_i18n | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_del_user_session | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_ai_llm_usage | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_ai_scope_stamp | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_api_playground_history | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_auth_matrix_result | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_board_post | 백업 | 26 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_business_place | 백업 | 7 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_company | 백업 | 7 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_conversion_rule | 백업 | 33 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_crud_matrix | 백업 | 3,345 | 0.2 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_custom_field_def | 백업 | 12 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_doc_render_log | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_doc_template | 백업 | 6 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_exchange_rate | 백업 | 52,381 | 3.3 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_external_api | 백업 | 3 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_external_api_key | 백업 | 9 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_favorite | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_favorite_folder | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_file | 백업 | 2,534 | 0.5 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_format_policy | 백업 | 1 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_hmp_user | 백업 | 537 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_home_service_rule | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_localized_holiday | 백업 | 41 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_log_error | 백업 | 12 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_log_login | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_log_privacy | 백업 | 16 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_log_role | 백업 | 4 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_log_role_grant | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_log_role_service | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_log_service | 백업 | 3,122 | 0.1 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_login_alias | 백업 | 3 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_manual | 백업 | 3 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_manual_screen_fp | 백업 | 5 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_message | 백업 | 7,626 | 0.5 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_msg_channel | 백업 | 4 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_msg_history | 백업 | 4 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_msg_template | 백업 | 9 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_org_assignment | 백업 | 2,251 | 0.2 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_org_structure | 백업 | 1 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_portlet_def | 백업 | 6 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_role | 백업 | 89 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_role_service | 백업 | 3,714 | 0.2 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_scheduler | 백업 | 1 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_security_audit | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_service | 백업 | 643 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_service_call_log | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_service_i18n | 백업 | 5,069 | 0.3 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_smart_doc | 백업 | 4 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_smart_doc_data | 백업 | 9 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_user_dashboard | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_user_preference | 백업 | 13 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_user_role | 백업 | 15 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_user_session | 백업 | 0 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_k_user_system | 백업 | 524 | 0 | N |  | Y |  |
| _bak_tenant_mig_20261029_tenant | 백업 | 2 | 0.1 | N | Y | Y |  |
| _bak_user_role_20261124_align | 백업 | 120 | 0.1 | N |  | Y |  |
| _bak_user_role_20261124b | 백업 | 118 | 0.1 | N |  | Y |  |
| _bak_user_role_deptfix_20261124 | 백업 | 11 | 0 | N |  | Y |  |
| _bak_user_role_erpadmin_sysadm_20261124 | 백업 | 1 | 0 | N |  | Y |  |
| _bak_user_system_ptnr_20261124 | 백업 | 19 | 0 | N |  | Y |  |
| _legacy_employee_user | 백업 | 0 | 0 | Y | Y | Y |  |
| _legacy_member | 백업 | 0 | 0 | Y | Y | Y |  |
| _legacy_partner_user | 백업 | 0 | 0 | Y | Y | Y |  |
| bak_20261208_erp_sysmenu_program | 백업 | 548 | 0.2 | N |  | N |  |
| bak_20261208_erp_sysmenu_role_service | 백업 | 1,293 | 0.3 | N |  | N |  |
| bak_20261208_erp_sysmenu_service | 백업 | 914 | 0.3 | N |  | N |  |
| bak_20261208_erp_sysmenu_service_i18n | 백업 | 11,102 | 2.0 | N |  | N |  |
| label_bak_sysid_20261124 | 백업 | 3,978 | 0.8 | N |  | Y |  |
| work_basis_bak_20261118_head_json | 백업 | 0 | 0 | Y |  | N |  |
| zz_bak_i18n20261113_code_group_i18n | 백업 | 531 | 0.1 | N |  | Y |  |
| zz_bak_i18n20261113_code_i18n | 백업 | 25,419 | 3.5 | N |  | Y |  |
| zz_bak_i18n20261113_label | 백업 | 265,860 | 44.6 | N |  | Y |  |
| zz_bak_i18n20261113_message | 백업 | 38,192 | 9.2 | N |  | Y |  |

## 7. 분류 방법과 한계

- 이름 규칙(정확한 이름 → 접두·접미 패턴, 먼저 맞는 규칙 우선)으로 1차 분류하고, 유형별·영역별 구성원 목록을 하나씩 검토해 어긋난 것을 개별 규칙으로 바로잡았다. 미분류 0.
- 행이 0 인 테이블이 591개다. 이들은 실제 값을 보지 못하고 이름·컬럼으로만 판정했다.
- Quartz 작업·트리거 정의(QRTZ_JOB_DETAILS 등)는 앱이 기동할 때 `scheduler` 테이블에서 다시 등록하는지 확인하지 못해 '정의'로 두고 데이터를 포함한다(소량).
- 민감 컬럼은 이름 패턴으로 찾았다. 이름에 드러나지 않는 민감 값(예: JSON 컬럼 안의 자격증명)은 놓칠 수 있으므로, 첫 export 뒤 결과 파일을 한 번 검색해 확인한다.
- 이 목록은 2026-12-09 시점이다. 도구는 이 CSV 로 만든 규칙 파일의 `types_file` 을 기준으로 삼는다(계획서 §5-2). 이후 생긴 테이블은 미분류로 처리한다. 5만 행 이하는 구조+데이터, 넘으면 구조만 export 하고, 민감 이름 칸은 자동으로 빼고 경고한다. 경고를 본 실행 담당자가 이 기준으로 유형을 정해 `types_file` 에 추가한다.
