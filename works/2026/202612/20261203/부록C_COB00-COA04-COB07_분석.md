# 공통 > 권한관리 3개 화면 처리 프로세스 및 변경 영향 분석 (COB00 · COA04 · COB07)

- 분석 방식: 읽기 전용 소스 판독 + DB SELECT(mcp__erp-h__sql_query, 스키마 HMP). 파일 수정·DB 쓰기·브라우저 실행 없음.
- 분석 일자: 2026-12-04
- 경로 약칭
  - E = D:\root\docs\DEV\vsc_workspaces\hmp202061112-herp\products-erp-h\app\src\main (erp-h)
  - P = D:\root\docs\DEV\vsc_workspaces\hmp202061112-hmpcoms\platform-hmp (hmp 플랫폼)
  - D = D:\root\docs\DEV\vsc_workspaces\hmp202061112-herp\products-erp-h\docs\work\common-asis (설계서)
- 표기: 「미확인」 = 소스·DB로 확인하지 못한 것 · 「해석」 = 코드 판독에 기반한 추론(실행 검증 없음)

---

## 0. 요약 (핵심 발견)

1. COB00·COA04 는 조회만 erp-h 자체 API(/usr/...)를 쓰고, 저장은 두 화면 모두 hmp 의 /employee-dept/save 한 곳으로 간다. 쓰기 대상 표는 HMP.employee_dept 한 표이며 두 화면은 같은 표의 부서 기준·사용자 기준 보기이다.
2. 두 화면이 만드는 행은 assign_type=CONCURRENT 고정이다([deptCrent.js:255](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L255), [deptCriteriaCrent.js:278](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L278)). DISPATCH 행은 두 화면에 보이지 않지만(매퍼 WHERE assign_type='CONCURRENT') 로그인·RULE 판정·현장 파인더에는 CONCURRENT 와 똑같이 반영된다.
3. employee_dept 변경은 즉시 반영 경로와 재로그인 경로로 갈린다. 즉시 = 저장 커밋 직후 UserMembershipChangedEvent → RoleRuleRecomputeListener 가 그 사용자 1명의 RULE 역할(user_role)을 재계산. 지연 = 이미 로그인한 세션의 헤더 부서 Select·활성 역할·홈 화면은 세션 컨텍스트에 고정되어 재로그인 또는 헤더 부서 전환 때 바뀐다.
4. ERP 시스템은 CONFIG ORG/header.org.source=membership 이다(DB 확인). 따라서 새 겸직 행은 user_role 부여가 없어도 헤더 부서 Select 에 나타나며, 그 부서를 고르면 COMMON 역할만 활성화된다(메뉴 빔). 겸직 추가만으로는 업무 메뉴 권한이 생기지 않는다.
5. 서버 검증은 설계서(52 §5.A3·§5.B5)보다 약하다. 기간 겹침 금지·시작일 ≤ 종료일 검증이 구현에 없다(EmployeeServiceImpl.createDept :627-651). 구현된 검증은 직원ID 필수·부서/시작일 필수·assign_type 값·본부서와 동일 부서 거부·PK 중복뿐이다.
6. 시작일(start_date)은 PK 구성 칼럼이라 변경이 불가능하다(updateDept 는 키로 행을 찾음 :657). COA04 는 시작일을 신규 행에서만 편집(editOnInsert, [deptCrent.js:307](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L307))하지만 COB00 은 STR_DT 에 editable 이 걸려 있다([deptCriteriaCrent.js:325](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L325)). 기존 행의 시작일을 고치면 저장 시 EMPLOYEE_DEPT_NOT_FOUND 가 날 것으로 판독된다(해석, 미실행).
7. 헤더 Select 의 「주소속 우선」 정렬은 membership provider 가 PRIMARY 를 내야 성립하나, employee_dept CHECK 는 CONCURRENT·DISPATCH 만 허용하고([02_tables.sql:67](../../../../../platform-hmp/feature-org-dept/src/main/resources/db/module/org_dept/install/mssql/02_tables.sql#L67)) DeptOrgMembershipProvider 는 employee_dept 행만 낸다(:49). 즉 employee_dept 에 겸직이 있는 사용자는 주소속보다 겸직 부서가 기본 시작 조직으로 뽑힐 수 있다(LoginServiceImpl.pickDefaultOrg :763-797, 해석).
8. COB07 은 home_service_rule 을 DSBD_<SEQ>_<U|D|R> 규칙으로 편집한다. 홈 판정은 개인 선택 → priority 높은 규칙 → 시스템 기본 순이고, deptIds 조건은 로그인 때 고른 현재 부서(currentDeptId)와 비교한다. 규칙 저장은 다른 사용자의 세션 캐시를 비우지 않아 다음 로그인(또는 부서 전환·언어 전환)부터 반영된다.
9. 실데이터: employee_dept 5행(CONCURRENT 2: 활성 1·종료 1 / DISPATCH 3 미종료, 5행 전부 SITE 부서), home_service_rule 2행. employee_dept 5행 중 hmp_user 와 연결되는 행은 0건(MCP 조회 기준).
10. ERP 용 규칙 중 COB07 화면에 보이는 것은 DSBD_ 패턴 1건뿐이다. ERP_DSBD_CS(priority 30)는 패턴 밖이라 COB07 목록에 안 보이지만 홈 판정에는 참여한다.

---

## 1. 화면별 처리 흐름

### 1.1 COB00 부서별겸직정보 (erp-h 이식본 [pages/co/deptCriteriaCrent.js](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js))

메뉴·권한 메타 (DB)
- 서비스 COB00: service_type SCREEN, use_yn Y, 상위 COB, program_id COB00 (HMP.service 조회)
- 프로그램 COB00: program_path co/deptCriteriaCrent, auth_max_level 2 (HMP.program 조회). 구 서비스 co_deptCriteriaCrent 는 use_yn=N 으로 남음.
- 역할 부여 role_service: group_dev 레벨 2, SYS_ADMIN 레벨 3 (2행). DB 의 role_service 레벨 3 은 program.auth_max_level 2 보다 높다(불일치, 영향 미확인).

흐름

| 순서 | 동작 | API / 처리 | 읽는·쓰는 표 | 근거 |
|---|---|---|---|---|
| 1 | 화면 열림 | searchOnLoad=true → getSheet1 → POST /usr/getGrd_DeptList | 읽기 HMP.dept, HMP.company | [deptCriteriaCrent.js:27](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L27), :161-166 · [DeptCriteriaCrentController.java:25-29](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/user/controller/DeptCriteriaCrentController.java#L25-L29) |
| 2 | 부서 목록 필터 | SITE 부서 전체 + (location_type NULL 또는 HEAD_OFFICE 이면서 use_yn='Y') 부서만 | HMP.dept | [erp-co-deptCriteriaCrent.xml:8-15](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCriteriaCrent.xml#L8-L15), :20-24 |
| 3 | 부서 행 선택 | watch sheet1Selection → getSheet2 완료 후 getSheet4 | - | [deptCriteriaCrent.js:112-117](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L112-L117) |
| 4 | 겸직 소속 + 본부서 소속 | POST /usr/getGrdMlt_DeptCrentUserList (ibSheet2 겸직 / ibSheet3 본부서) | 읽기 HMP.employee_dept(assign_type='CONCURRENT', 종료분 포함), hmp_user, employee, user_i18n, user_company, fn_code | [erp-co-deptCriteriaCrent.xml:29-49](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCriteriaCrent.xml#L29-L49)(겸직), :52-64(본부서) · [DeptCriteriaCrentService.java:35-42](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/user/service/DeptCriteriaCrentService.java#L35-L42) |
| 5 | 미소속 사용자 | POST /usr/getGrd_UnselectedUserList | 읽기 user_company(MAIN), employee, employee_dept | [erp-co-deptCriteriaCrent.xml:67-86](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCriteriaCrent.xml#L67-L86) · [DeptCriteriaCrentController.java:39-44](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/user/controller/DeptCriteriaCrentController.java#L39-L44) |
| 6 | 추가(↔ 버튼) | sheet4 체크 행을 sheet2 에 addRow(시작=오늘, 종료=+3개월, CNN_TP 'M') → 즉시 autoSave | - | [deptCriteriaCrent.js:238-255](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L238-L255) |
| 7 | 종료일 수정 | END_DT 셀 편집 확정 → autoSave(저장 버튼 없음) | - | [deptCriteriaCrent.js:210-213](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L210-L213) |
| 8 | 삭제 | 행 삭제 → 확인창 → autoSave. CNN_TP='A'(자동연계)면 삭제 불가 안내 | - | [deptCriteriaCrent.js:219-228](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L219-L228), :274 |
| 9 | 저장 | POST /employee-dept/save (inserted/updated/deleted 한 번, 한 트랜잭션) | 쓰기 HMP.employee_dept | [deptCriteriaCrent.js:265-286](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L265-L286) · [EmployeeDeptController.java:73-79](../../../../../platform-hmp/feature-employee/src/main/java/hmplus/framework/employee/controller/EmployeeDeptController.java#L73-L79) · [EmployeeServiceImpl.java:696-714](../../../../../platform-hmp/feature-employee/src/main/java/hmplus/framework/employee/service/EmployeeServiceImpl.java#L696-L714) |
| 10 | 재조회 | autoSave finally 에서 reloadCrent(getSheet2 + getSheet4) | - | [deptCriteriaCrent.js:201-203](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L201-L203), :230-235 |

저장 DTO
- 행 → { employeeId, deptId=마스터 부서, startDate, assignType='CONCURRENT', endDate } ([deptCriteriaCrent.js:276-279](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L276-L279)). duty·job·position 은 보내지 않는다.
- 직원ID 없는 사용자는 화면에서 차단(:243-245, :271-272)하고 서버도 REQUIRED_FIELD_MISSING 으로 거부([EmployeeServiceImpl.java:631-633](../../../../../platform-hmp/feature-employee/src/main/java/hmplus/framework/employee/service/EmployeeServiceImpl.java#L631-L633)).

화면 쪽 가드
- 종료일 필수: noEnd 검사 후 알림([deptCriteriaCrent.js:191-199](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L191-L199)). 종료일 없는 행은 저장하지 않고 서버 값으로 되돌린다.
- 변경분이 있으면 조회·부서 이동 전에 확인(WRN001, :129-135).
- 편집 가능 여부는 파라미터 EDIT_YN 이 '0' 이 아니면 true(:124-127).

필요 @AuthLevel
- 조회 3개 API: @AuthLevel(1) ([DeptCriteriaCrentController.java:26](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/user/controller/DeptCriteriaCrentController.java#L26),33,40)
- 저장 /employee-dept/save: @AuthLevel(2) ([EmployeeDeptController.java:75](../../../../../platform-hmp/feature-employee/src/main/java/hmplus/framework/employee/controller/EmployeeDeptController.java#L75)). 삭제도 같은 save 경로이므로 레벨 2 로 처리된다(레벨 3 불필요).
- ↔ 버튼 :authLevel="2" ([deptCriteriaCrent.js:329](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js#L329))

검증·제약 (서버, EmployeeServiceImpl)
- createDept :627-651 — employeeId 필수, deptId·startDate 필수(EMPLOYEE_DEPT_REQUIRED), assign_type 은 CONCURRENT/DISPATCH 중 하나(:76, :349-354), 본부서(employee.dept_id)와 같으면 거부(EMPLOYEE_DEPT_SAME_AS_PRIMARY), PK(employee_id, dept_id, start_date) 중복 거부(EMPLOYEE_DEPT_DUPLICATE).
- updateDept :653-668 — 키(employeeId, deptId, startDate)로 행을 찾고, null 이 아닌 값만 반영. endDate 가 null 이면 변경 없음(종료일을 비우는 수정은 불가).
- deleteDept :670-679 — 키로 삭제.
- 기간 겹침·시작일 ≤ 종료일: 구현 없음. DDL 에도 end_date ≥ start_date CHECK 없음([02_tables.sql:42-67](../../../../../platform-hmp/feature-org-dept/src/main/resources/db/module/org_dept/install/mssql/02_tables.sql#L42-L67), schema_info 확인: PK + 인덱스만 있고 FK 없음). 설계서 52 §5.A3("같은 (employee_id, dept_id) 기간 겹침 금지(서비스 검사)")·§5.B5("시작일 ≤ 종료일 · 기간 겹침 거부")와 구현이 다름.
- PK 에 start_date 포함 → 시작일 변경 = 삭제 후 삽입이어야 함. 두 화면은 이를 하나의 저장으로 처리하는 기능이 없고, 신규 행의 시작일만 입력 가능하게 설계([deptCriteriaCrent.js](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCriteriaCrent.js) 헤더 주석 :13-15).
- 같은 (직원, 부서)에 시작일이 다른 행이 여러 개 생길 수 있다. 목록 조회는 이를 모두 표시한다.

관찰 사항
- STR_DT 컬럼 속성이 COB00 은 editable(:325), COA04 는 editOnInsert([deptCrent.js:307](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L307)). COB00 에서 기존 행 시작일을 편집하면, 이후 END_DT 편집·삭제 등의 autoSave 때 updated 목록에 새 시작일이 담겨 서버 키 조회에 실패할 수 있다(해석, 실행 미검증). onCellEdit 은 END_DT 필드 편집만 autoSave 를 일으킨다(:210-213).
- erp-h 에는 같은 일을 하는 별도 엔드포인트 /usr/setGrd_DeptCriteriaCrent·/usr/setGrd_DeptCrent 가 UsrAsisController 에 있다([UsrAsisController.java:117-139](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/user/controller/UsrAsisController.java#L117-L139), 둘 다 @AuthLevel(2), 내부에서 employeeService.batchSaveDepts 호출). 두 화면 JS 는 이 주소를 호출하지 않고(erp-h pages 에서 /employee-dept/save 만 호출, Grep 확인) 컨트롤러 주석도 "두지 않는다"라고 되어 있어([DeptCrentController.java:39](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/user/controller/DeptCrentController.java#L39), [DeptCriteriaCrentController.java:46](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/user/controller/DeptCriteriaCrentController.java#L46)) 소스 내 설명이 서로 어긋난다. 다른 화면 또는 외부 호출자 사용 여부는 미확인.

### 1.2 COA04 사용자겸직정보 (erp-h 이식본 [pages/co/deptCrent.js](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js))

메뉴·권한 메타 (DB)
- 서비스 COA04: SCREEN, use_yn Y, 상위 COB, program_id COA04. 프로그램 COA04: program_path co/deptCrent, auth_max_level 2.
- role_service: group_dev 2, SYS_ADMIN 3. 구 서비스 co_deptCrent 는 use_yn=N.
- 참고: D\[71-매핑-화면-API.tsv:15](../../../../../../hmp202061112-herp/products-erp-h/docs/work/common-asis/71-매핑-화면-API.tsv#L15) 는 COA04 를 "hmp ca-org-assignment 화면을 AS-IS ID 로 띄운다"고 적고 있으나, DB 의 program COA04.program_path 는 co/deptCrent(erp-h 이식본)이다. 현재 실제 구현은 DB·소스 기준 이식본이다.

흐름

| 순서 | 동작 | API / 처리 | 읽는·쓰는 표 | 근거 |
|---|---|---|---|---|
| 1 | 화면 열림 | getSheet1 → POST /usr/deptCrent/getGrd_UserList | 읽기 user_company(MAIN), hmp_user, employee, user_i18n, dept, company, employee_dept(CNT) | [deptCrent.js:146-151](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L146-L151) · [DeptCrentController.java:25-30](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/user/controller/DeptCrentController.java#L25-L30) · [erp-co-deptCrent.xml:21-39](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCrent.xml#L21-L39) |
| 2 | 사용자 행 선택 | watch sheet1Selection(변경분 있으면 확인, 취소 시 되돌림) → get_Sheet2 | - | [deptCrent.js:104-114](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L104-L114) |
| 3 | 겸직 부서 + 미선택 부서 | POST /usr/deptCrent/getGrdMlt_DeptCrentList (ibSheet2 / ibSheet3) | 읽기 employee_dept(CONCURRENT, 종료분 포함), dept, hmp_user, company, user_company, employee | [erp-co-deptCrent.xml:45-62](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCrent.xml#L45-L62)(겸직), :66-81(미선택) |
| 4 | 추가(↔) | sheet3 체크 부서를 sheet2 에 addRow(시작=오늘, 종료=+3개월, CNN_TP 'M') → autoSave | - | [deptCrent.js:218-234](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L218-L234) |
| 5 | 종료일 수정·삭제 | END_DT 편집 확정 / 행 삭제(확인창) → autoSave | - | [deptCrent.js:197-215](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L197-L215) |
| 6 | 저장 | POST /employee-dept/save → finally 재조회, base.CNT = 겸직 행수 | 쓰기 HMP.employee_dept | [deptCrent.js:244-269](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L244-L269) |

미선택 부서 목록 규칙 ([erp-co-deptCrent.xml:66-81](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCrent.xml#L66-L81))
- 후보 부서 = COB00 과 동일한 deptAll(SITE 전체 + 사용 중 본사). 같은 법인(#{corpCd}) 부서만.
- 이미 CONCURRENT 행이 있는 부서(종료분 포함) 제외, 본부서(employee.dept_id) 제외.
- 종료된 겸직 행이 있는 부서도 "이미 겸직" 으로 판정되어 미선택 목록에서 빠진다(NOT IN 서브쿼리에 종료일 조건 없음). 종료된 부서를 다시 겸직시키려면 기존 행의 종료일을 고쳐야 한다.
- COB00 쪽 미선택 사용자 목록도 같은 방식(종료분 포함 제외, [erp-co-deptCriteriaCrent.xml:79-85](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCriteriaCrent.xml#L79-L85)).

CNT 계산: 사용자별 CONCURRENT 전 행 수(종료분 포함) ([erp-co-deptCrent.xml:25-27](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCrent.xml#L25-L27)).

필요 @AuthLevel: 조회 2개 @AuthLevel(1) ([DeptCrentController.java:26](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/user/controller/DeptCrentController.java#L26),33), 저장 /employee-dept/save @AuthLevel(2), ↔ 버튼 authLevel 2 ([deptCrent.js:313](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/pages/co/deptCrent.js#L313)).

검증·제약: COB00 과 동일한 서버 검증(1.1). 화면 가드: 직원ID 없는 사용자 차단(:222, :249), 자동연계 삭제 차단(:250-251), 종료일 필수(:178-186). 삭제된 행의 employeeId 는 행 값 또는 마스터 사용자 값(:254).

### 1.3 COB07 대시보드 (program_id dashboard-auth, hmp feature-personal)

메뉴·권한 메타 (DB)
- 서비스 COB07: SCREEN, use_yn Y, 상위 COB, program_id dashboard-auth. 프로그램 dashboard-auth: program_path dashboard/dashboard-auth, auth_max_level 2 (level3 용어는 AUTH_TERM_INPUT). 또 하나의 서비스 ca-home-service-rule 은 use_yn=N 으로 같은 program_id 를 가리킨다.
- role_service COB07: group_dev 2, SYS_ADMIN 3.
- 프로그램 COB07 행(program_path dashboard/home-service-rule)이 별도로 있으나 서비스 COB07 은 program_id dashboard-auth 를 쓴다(HMP.service 조회). COB07 프로그램 행의 사용처는 미확인.

흐름

| 순서 | 동작 | API / 처리 | 읽는·쓰는 표 | 근거 |
|---|---|---|---|---|
| 1 | 화면 열림 | searchOnLoad → POST /sys/home-service/dashboard-auth-list (@AuthLevel(1)) | 읽기 HMP.home_service_rule | [dashboard-auth.js:24](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js#L24), :88-95 · [HomeServiceController.java:104-109](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/controller/HomeServiceController.java#L104-L109) |
| 2 | 목록 조립 | rule_id 가 DSBD_<SEQ>_<U|D|R> 패턴인 행만 읽어 SEQ 별 1행으로 합침. service_id·rule_name·remark 는 마지막으로 읽힌 부분에서, userIds/deptIds/roleIds 는 U/D/R 각각에서 | home_service_rule | [HomeServiceServiceImpl.java:186-209](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L186-L209) |
| 3 | 편집 | 서비스(URL) 파인더(service 종류), 명칭, 사용자·부서·권한그룹 쉼표 문자열, 비고 | - | [dashboard-auth.js:108-117](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js#L108-L117) |
| 4 | 저장 | POST /sys/home-service/dashboard-auth-save (@AuthLevel(2)). 삭제 행이 있으면 ServiceGrantLookup.allows("home-service", 3) 필요, 없으면 ACCESS_DENIED | 쓰기 home_service_rule | [HomeServiceController.java:111-122](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/controller/HomeServiceController.java#L111-L122) |
| 5 | 서버 처리 | deleted: 3개 규칙(U·D·R) 삭제 → updated: upsert → inserted: nextSeq 부터 upsert | home_service_rule | [HomeServiceServiceImpl.java:213-230](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L213-L230) |
| 6 | 행 upsert 검증 | service_id 필수 · 해당 service 행이 있어야 하고 FOLDER/SECTION 불가(NOT_FOUND) · 사용자 코드는 hmp_user, 부서 코드는 OrgScopeProvider(DEPT) 이름 조회, 권한그룹은 role 에 있어야 함(DASHBOARD_AUTH_UNKNOWN_CODE) | hmp_user, dept, role, service | [HomeServiceServiceImpl.java:232-244](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L232-L244), :312-316 |
| 7 | 규칙 분해 | U 칸 → DSBD_n_U(priority 30, userIds), D 칸 → DSBD_n_D(priority 20, deptIds), R 칸 → DSBD_n_R(priority 20, roleIds). 칸이 비면 그 규칙 삭제. 세 칸이 모두 비면 _U 를 use_yn='N', 조건 없음의 자리 행으로 남김 | home_service_rule | [HomeServiceServiceImpl.java:181-184](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L181-L184), :245-274 |
| 8 | 저장 뒤 | 재조회. 화면 안내문은 "홈 화면 반영은 다음 로그인부터" | - | [dashboard-auth.js:6](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js#L6), :66-77 |

규칙·제약
- SEQ 는 화면에 표시만 하고 편집 불가(editable=false). 신규 SEQ = 기존 DSBD_ 패턴 최대값 + 1 (:276-283).
- 하나의 행이 최대 3개 규칙 행이므로, 같은 SEQ 의 U·D·R 규칙은 AND 가 아니라 서로 독립 규칙(각각 OR 로 먼저 맞는 것이 이김)이다. 우선순위: 사용자 지정(30) > 부서·권한그룹(20, 동순위는 rule_id 오름차순) ([HomeServiceServiceImpl.java:90](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L90), :181-182).
- 코드 입력 방식은 쉼표 문자열(최대 200자, [dashboard-auth.js:113-115](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js#L113-L115)).
- 삭제 권한: 화면은 app.page.authLevel >= 3 일 때만 삭제 UI([dashboard-auth.js:108](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js#L108)), 서버는 save 가 레벨 2 이고 삭제 시 레벨 3 추가 검사. 그러나 program.auth_max_level 은 2 이고 DB 에서 레벨 3 을 가진 역할은 SYS_ADMIN 뿐이다.
- 이 화면의 API 는 requireAdmin() 을 거치지 않는다(rule-list/rule-save 는 systemAdmin 필수, [HomeServiceController.java:66-68](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/controller/HomeServiceController.java#L66-L68), 74-76 대비 :104-122). 접근 통제는 메뉴 권한(role_service)에만 의존.

---

## 2. 영향 분석

### 2.1 공통 전제 (소스로 확인한 반영 경로)

A. employee_dept 쓰기 → 즉시 처리
- EmployeeServiceImpl.createDept/updateDept/deleteDept 는 각각 deptMembershipChanged 를 호출(:649, :666, :678). 해당 직원의 hmp_user 계정마다 UserMembershipChangedEvent 를 발행(:686-694).
- RoleRuleRecomputeListener.onMembershipChanged: AFTER_COMMIT · REQUIRES_NEW 로 evaluateAndApply(userId, systemId) 실행([RoleRuleRecomputeListener.java:38-54](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/RoleRuleRecomputeListener.java#L38-L54)). 실패해도 소속 변경은 되돌리지 않고 경고만 남기며, 주기 배치 ROLE_RULE_SYNC 가 다음에 맞춘다(:27-28 주석, 스케줄러 [15_scheduler.sql:23](../../../../../platform-hmp/core/src/main/resources/db/module/core/install/common/15_scheduler.sql#L23) 의 cron 0 10 1 * * ?).
- 그 밖의 employee_dept 쓰기 경로(동일 이벤트 발행): DeptOrgMembershipProvider add/remove(:56-94), DeptConcurrentAssignmentGrantor(:40-66, 겸직 신청 승인).
- 이벤트를 발행하지 않는 쓰기 경로: erp-h SrAuthReqGwAprvService 의 겸직 신청 승인 처리는 MyBatis 로 employee_dept 에 직접 INSERT/UPDATE 한다([erp-SrAuthReqAprvGwMapper.xml:96-125](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-SrAuthReqAprvGwMapper.xml#L96-L125), [SrAuthReqGwAprvService.java:166-190](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/srequest/service/SrAuthReqGwAprvService.java#L166-L190)). erp-h 소스 전체 Grep 에서 UserMembershipChangedEvent·publishEvent·evaluateAndApply 호출은 없고(recomputeAll 은 [DeptMngService.java:200](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/dept/service/DeptMngService.java#L200) 의 HR 동기화 버튼뿐), 이 경로의 RULE 재계산은 다음 배치 또는 HR 동기화까지 지연된다. (같은 서비스가 역할 10010/10020 을 user_role 에 직접 부여함: [SrAuthReqGwAprvService.java:236-239](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/srequest/service/SrAuthReqGwAprvService.java#L236-L239))

B. 소속을 읽는 방식 두 가지 (같은 employee_dept 인데 필터가 다름)
- getUserScopes/getUserScopeIds/getUsersInScope = 뷰 v_employee_dept_all(employee.dept_id 주소속 MAIN + employee_dept 전 행 UNION ALL)에서 end_date IS NULL OR end_date ≥ 오늘만 거름. start_date 필터가 없어 미래 시작 행도 즉시 소속으로 잡힌다([DeptRepositoryImpl.java:25-33](../../../../../platform-hmp/feature-org-dept/src/main/java/hmplus/framework/org/dept/repository/DeptRepositoryImpl.java#L25-L33), 37-44 · 뷰 [04_views.sql:6-11](../../../../../platform-hmp/feature-org-dept/src/main/resources/db/module/org_dept/install/mssql/04_views.sql#L6-L11) · [DeptOrgScopeProvider.java:87-106](../../../../../platform-hmp/feature-org-dept/src/main/java/hmplus/framework/org/dept/provider/DeptOrgScopeProvider.java#L87-L106)).
- getMemberships = employee_dept 만 읽고 end_date 필터만 적용([DeptOrgMembershipProvider.java:43-54](../../../../../platform-hmp/feature-org-dept/src/main/java/hmplus/framework/org/dept/provider/DeptOrgMembershipProvider.java#L43-L54)). 헤더 목록 쪽 LoginServiceImpl.membershipOrgs 가 추가로 start_date 가 미래인 행을 제외(:1306-1325).
- 결론: 미래 시작일 겸직은 RULE 판정(getUserScopes 기반)에는 즉시 반영되지만 헤더 Select 목록에는 시작일이 되기 전까지 나타나지 않는다(해석, 코드 판독).

C. 세션 반영
- 로그인 활성 조직·역할은 UserContext 에 고정되고, 홈 화면은 세션 캐시 CTX_BASE 에 실린다([LocalPageContextProvider.java:381-395](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/provider/LocalPageContextProvider.java#L381-L395), :1603-1631). 캐시는 역할/조직 전환([RoleController.java:130](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/controller/RoleController.java#L130))·언어 전환([LanguageController.java:146](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/controller/LanguageController.java#L146))·설정 세대 변경([LocalPageContextProvider.java:162-175](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/provider/LocalPageContextProvider.java#L162-L175))·내 홈 저장([HomeServiceController.java:144-145](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/controller/HomeServiceController.java#L144-L145))에서만 비워진다.
- 따라서 이미 로그인한 사용자의 겸직·홈 규칙 변경은 재로그인 또는 헤더 부서 전환 전에는 활성 역할·홈에 나타나지 않는다. 헤더 Select 목록 자체는 서버 RoleInfo 로 로그인 시 만들어진다(LoginServiceImpl.orgRoleInfos :1333-1364). 목록을 갱신하는 호출 시점(페이지 로드/로그인 응답 재조회 등)은 미확인.

D. 실제 환경 설정 (DB, HMP.config)
- ORG/header.org.source = membership (system_id ERP, 동일값 4행)
- ORG/site.model = DEPT (ERP) · ORG_UNIT (HMP)
- ORG/multi-structure.enabled = Y

### 2.2 변경 유형별 영향표 — employee_dept 겸직 행 추가 / 종료일 변경 / 삭제

| 변경 유형 | 즉시 영향 | 지연(재로그인·재계산) 영향 | 영향받는 프로그램/코드(파일:줄) | 확인 근거 |
|---|---|---|---|---|
| 겸직 행 추가 (COB00 ↔ / COA04 ↔) | 1) COB00·COA04 목록(양 화면, 종료분 포함 표시)<br>2) 그 사용자 RULE 역할 재계산 즉시 실행: 소속 스코프(getUserScopes)에 새 부서 포함 → COMPANY 조건(본사/현장) 역할이 조직별로 한 행씩 부여<br>3) 현장 직원 파인더·인사 직원검색(includeConcurrent)에 오늘 유효 기간으로 노출<br>4) COB03(user-auth) 사용자 List 에 (사용자, 겸직부서) 행 추가 | 5) 헤더 부서 Select: 이미 로그인한 세션은 재로그인·재조회 전 미반영, 새 로그인부터 membership 목록(겸직 부서)에 노출. 부여(user_role) 없으면 선택 시 COMMON 역할만 활성(메뉴 빔)<br>6) 로그인 시 기본 시작 조직: 마지막 사용 조직(user_preference)이 없으면 소속 목록 첫 항목(겸직이 먼저일 수 있음)<br>7) 홈 화면: 새 조직을 고르거나 재로그인하면 deptIds 규칙이 새 currentDeptId 로 재판정<br>8) 미래 시작일 행은 RULE(뷰)에는 즉시, 헤더 목록에는 시작일부터 | 저장: [EmployeeServiceImpl.java:627-651](../../../../../platform-hmp/feature-employee/src/main/java/hmplus/framework/employee/service/EmployeeServiceImpl.java#L627-L651)(createDept), :686-694(이벤트)<br>RULE: [RoleRuleRecomputeListener.java:38-54](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/RoleRuleRecomputeListener.java#L38-L54) · [RoleRuleServiceImpl.java:102-149](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/RoleRuleServiceImpl.java#L102-L149), :178-213 · [DeptLocationTypeConditionResolver.java:95-114](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/DeptLocationTypeConditionResolver.java#L95-L114)(ERP site.model=DEPT → dept.location_type 으로 본사/현장 판정, 현장 겸직 → 현장 역할) · [OrgScopeConditionResolver.java:46-66](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/OrgScopeConditionResolver.java#L46-L66)(DEPT 조건) · [DeptOrgScopeProvider.java:102-106](../../../../../platform-hmp/feature-org-dept/src/main/java/hmplus/framework/org/dept/provider/DeptOrgScopeProvider.java#L102-L106)<br>헤더/로그인: [LoginServiceImpl.java:763-797](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/auth/LoginServiceImpl.java#L763-L797)(pickDefaultOrg), :1306-1325(membershipOrgs), :1333-1364(orgRoleInfos), :862-929(applyActiveOrg, 부여 없는 소속 조직 허용 :895-904)<br>파인더: [erp-cmz-cmCodeFind.xml:394-402](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-cmz-cmCodeFind.xml#L394-L402) · [EmployeeServiceImpl.java:221-231](../../../../../platform-hmp/feature-employee/src/main/java/hmplus/framework/employee/service/EmployeeServiceImpl.java#L221-L231)<br>COB03: [UserAuthService.java:85-90](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/UserAuthService.java#L85-L90) | 코드 판독 + 설정 DB 값(2.1 D). 로그인 화면 실동작 미실행 |
| 종료일 변경 (연장·단축) | 1) 두 화면 STATUS(종료일이 오늘 전이면 ENDED, 아니면 CONFIRMED) 즉시 재계산<br>2) RULE 재계산 즉시: 이미 부여된 조직별 RULE 행의 end_date 를 소속 종료일에 맞춰 갱신(열린 소속 있으면 end_date 없음, 아니면 가장 늦은 종료일)<br>3) 종료일이 오늘 이전으로 바뀌면 소속에서 빠지고 해당 조직의 RULE 부여가 회수(applyPerOrg) | 4) 세션: 이미 로그인한 세션의 활성 조직/역할은 유지 → 만료된 겸직 조직을 계속 쓸 수 있는지는 재로그인 시점까지 세션 컨텍스트에 달림(회수된 user_role 은 이후 요청 검증 방식에 따라 다름, 미확인)<br>5) 주기 배치 ROLE_EXPIRY(권한 만료 회수)·ROLE_RULE_SYNC 가 일 1회 보정<br>6) 종료일은 비울 수 없음(화면 required + updateDept 가 null 을 무시) | 저장: [EmployeeServiceImpl.java:653-668](../../../../../platform-hmp/feature-employee/src/main/java/hmplus/framework/employee/service/EmployeeServiceImpl.java#L653-L668)(updateDept 의 endDate null 무시 :664)<br>RULE 종료일 동기: [RoleRuleServiceImpl.java:183-192](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/RoleRuleServiceImpl.java#L183-L192), :216-245<br>회수: [RoleRuleServiceImpl.java:204-211](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/RoleRuleServiceImpl.java#L204-L211), :151-170(revokeOrphanedRuleGrants — 소속이 없어진 RULE 부여를 배치에서 회수)<br>배치: [15_scheduler.sql:23-24](../../../../../platform-hmp/core/src/main/resources/db/module/core/install/common/15_scheduler.sql#L23-L24)(ROLE_RULE_SYNC 01:10 · ROLE_EXPIRY 01:20, cron 문자열 기준) · [RoleExpiryJob.java:57](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/scheduler/RoleExpiryJob.java#L57)<br>COA04/COB00 STATUS: [erp-co-deptCrent.xml:46](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCrent.xml#L46) · [erp-co-deptCriteriaCrent.xml:41](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCriteriaCrent.xml#L41) | 코드 판독. 배치 사용 여부는 scheduler.use_yn 미조회(미확인) |
| 겸직 행 삭제 | 1) 두 화면 목록·CNT 에서 즉시 제거. 삭제된 부서는 미선택 목록에 다시 나타남<br>2) RULE 재계산 즉시: 그 조직에 붙었던 RULE 부여(user_role grant_type=RULE) 회수 + 로그<br>3) 현장 직원 파인더·직원검색·COB03 목록에서 제거 | 4) 수동 부여(grant_type 이 RULE 이 아닌 user_role, 겸직 신청 승인으로 부여한 권한그룹)는 자동 회수되지 않음 — 회수는 RULE 부여만 대상(applyPerOrg 의 existing 은 RULE 행만, [RoleRuleServiceImpl.java:108-109](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/RoleRuleServiceImpl.java#L108-L109), :204-211)<br>5) 이미 로그인한 세션의 헤더 목록·활성 역할은 재로그인 전 유지<br>6) 부서 삭제 가드: 이 부서를 가리키는 employee_dept 행이 남아 있으면 부서 삭제 불가(COB 부서관리) | 삭제: [EmployeeServiceImpl.java:670-679](../../../../../platform-hmp/feature-employee/src/main/java/hmplus/framework/employee/service/EmployeeServiceImpl.java#L670-L679) · 부서 삭제 가드 [DeptMngMapper.java:19-27](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/dept/mapper/DeptMngMapper.java#L19-L27)(countDeptRef 에 employee_dept 포함)<br>COB03: [UserAuthService.java:85](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/UserAuthService.java#L85) · [UserOwnDeptGuard.java:43-57](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/UserOwnDeptGuard.java#L43-L57)(삭제된 부서는 이후 부여 시 소속 검증 실패 가능: [RoleManageController.java:970](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/controller/RoleManageController.java#L970), [AuthGroupService.java:538](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/AuthGroupService.java#L538), [UserAuthService.java:197](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/UserAuthService.java#L197)) | 코드 판독 |
| assign_type 이 CONCURRENT 가 아닌 DISPATCH 행 | 두 화면에는 보이지 않으나 아래 소비처는 모두 동일 반영 | 위 항목과 동일 | 소비처 중 assign_type 필터가 CONCURRENT 만인 곳: 두 화면 매퍼, [erp-co-authMapp.xml:60-65](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-authMapp.xml#L60-L65)(사용자권한 List 의 겸직 행). CONCURRENT+DISPATCH 둘 다인 곳: [erp-common-siteStaff.xml:30](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-common-siteStaff.xml#L30), [erp-co-permit.xml:57-58](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-permit.xml#L57-L58), [erp-cmz-cmCodeFind.xml:392-393](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-cmz-cmCodeFind.xml#L392-L393). 필터 없는 곳: [erp-co-usrAuthInfo.xml:46](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-usrAuthInfo.xml#L46), 뷰 v_employee_dept_all(RULE·로그인) | 소스 판독. 실데이터 DISPATCH 3행(2.4 참조) |

소비처 상세 (employee_dept 를 읽는 곳 전수, Grep 기준)

hmp 플랫폼
- 소속 SPI: [DeptOrgMembershipProvider.java:43-54](../../../../../platform-hmp/feature-org-dept/src/main/java/hmplus/framework/org/dept/provider/DeptOrgMembershipProvider.java#L43-L54), [DeptOrgScopeProvider.java:87-106](../../../../../platform-hmp/feature-org-dept/src/main/java/hmplus/framework/org/dept/provider/DeptOrgScopeProvider.java#L87-L106), [DeptRepositoryImpl.java:25-44](../../../../../platform-hmp/feature-org-dept/src/main/java/hmplus/framework/org/dept/repository/DeptRepositoryImpl.java#L25-L44)(뷰 조회)
- 로그인·헤더: [LoginServiceImpl.java:763-797](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/auth/LoginServiceImpl.java#L763-L797), :1306-1364, :862-929
- RULE: [RoleRuleServiceImpl.java](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/RoleRuleServiceImpl.java)(위 표), [DeptLocationTypeConditionResolver.java](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/DeptLocationTypeConditionResolver.java), [OrgScopeConditionResolver.java](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/OrgScopeConditionResolver.java), AssignRuleEvaluator(조건 0개 역할은 평가 대상 아님: isSatisfied 의 conditions.isEmpty() → false)
- 부여 가드: [UserOwnDeptGuard.java:43-57](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/UserOwnDeptGuard.java#L43-L57) → [RoleManageController.java:970](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/controller/RoleManageController.java#L970) · [AuthGroupService.java:538](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/AuthGroupService.java#L538), :577 · [UserAuthService.java:197](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/UserAuthService.java#L197)
- COB03 사용자 List: [UserAuthService.java:85-90](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/UserAuthService.java#L85-L90) (주소속 + 유효 겸직 행당 1행)
- 소속 스코프 소비처: [UserScopeController.java:137](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/controller/UserScopeController.java#L137)(사용자 전체 소속 목록) · [BoardServiceImpl.java:136](../../../../../platform-hmp/feature-board/src/main/java/hmplus/framework/board/service/BoardServiceImpl.java#L136)(게시판 열람 대상 조직) · [MsgBulkSendServiceImpl.java:147](../../../../../platform-hmp/feature-messaging/src/main/java/hmplus/framework/messaging/MsgBulkSendServiceImpl.java#L147)(조직 단위 일괄발송 수신자, getUsersInScope) · [CompanyAccessScope.java:222](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/CompanyAccessScope.java#L222)(회사 범위 사용자 집합, getUsersInScope)
- 직원 검색: [EmployeeServiceImpl.java:221-231](../../../../../platform-hmp/feature-employee/src/main/java/hmplus/framework/employee/service/EmployeeServiceImpl.java#L221-L231)(includeConcurrent 로 해당 부서에 오늘 유효한 겸직자 포함)
- 겸직 신청 승인([RoleRequestService.java:480-491](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/service/RoleRequestService.java#L480-L491) → [DeptConcurrentAssignmentGrantor.java:40-66](../../../../../platform-hmp/feature-org-dept/src/main/java/hmplus/framework/org/dept/provider/DeptConcurrentAssignmentGrantor.java#L40-L66)): 같은 (직원,부서)에 유효 겸직이 있으면 새 행 없이 종료일만 연장

erp-h
- COB00·COA04 매퍼(위 1장)
- 사용자권한 List(겸직 행): [erp-co-authMapp.xml:55-70](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-authMapp.xml#L55-L70) (CONCURRENT, 종료일 ≥ 오늘, 시작일 필터 없음)
- 권한정보 로스터: [erp-co-usrAuthInfo.xml:46-49](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-usrAuthInfo.xml#L46-L49) (assign_type·기간 필터 없음)
- 모바일 권한매핑: [erp-co-mobileAuthMapp.xml:37](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-mobileAuthMapp.xml#L37), :55 (v_employee_dept_all)
- 세션검증 예외 겸직현장: [erp-co-permit.xml:40-60](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-permit.xml#L40-L60) (CONCURRENT·DISPATCH, 기간 내, location_type='SITE', 겸직그룹 user_role 필요)
- 현장담당자 판정: [erp-common-siteStaff.xml:24-33](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-common-siteStaff.xml#L24-L33) (SITE 부서에 대한 DISPATCH/CONCURRENT 행 수 합산, 기간 조건은 해당 쿼리 하단에 있는지 미확인)
- 현장 직원 파인더: [erp-cmz-cmCodeFind.xml:370-403](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-cmz-cmCodeFind.xml#L370-L403) (오늘 유효 기간)
- 부서 삭제 가드: [DeptMngMapper.java:19-27](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/dept/mapper/DeptMngMapper.java#L19-L27)
- 겸직 신청 승인: [erp-SrAuthReqAprvGwMapper.xml:88-130](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-SrAuthReqAprvGwMapper.xml#L88-L130), [SrAuthReqGwAprvService.java:166-190](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/srequest/service/SrAuthReqGwAprvService.java#L166-L190) (직접 SQL 쓰기, 이벤트 미발행)
- HR 동기화 버튼: [DeptMngService.java:189-205](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/java/hmplus/erp/co/dept/service/DeptMngService.java#L189-L205) (recomputeAll("ERP") 전체 재계산)
- 조회범위: 아래 별도 항목

조회범위(부서 스코프)에 대한 영향
- 데이터 범위(DataScopeResolver)는 로그인·전환 때 고른 「조직+역할」의 조직(user_role.org_type·org_id)을 기준점으로 해석하며 "소속 부서가 아니다"라고 명시한다([DataScopeResolver.java:62-70](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/DataScopeResolver.java#L62-L70) 주석, [RowScopeResolver.java:215-230](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/RowScopeResolver.java#L215-L230) 에서 user_role 의 assignedScope 를 앵커로 사용, 앵커가 없을 때만 현재 조직·프로필 부서로 폴백).
- 즉 employee_dept 겸직은 조회범위를 직접 넓히지 않는다. 경로는 (a) RULE 재계산이 부여하는 user_role(조직 앵커) 또는 (b) 헤더에서 겸직 부서를 선택해 현재 조직이 바뀌는 것뿐이다. 겸직 부서를 선택했는데 부여가 없으면 COMMON 역할만 활성이라 업무 화면 조회 자체가 비활성이다.
- ORG_UNIT 소속은 [ServiceAccessInterceptor.java:316-320](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/interceptor/ServiceAccessInterceptor.java#L316-L320) 에서 TYPE_ORG_UNIT 만 로드(multi-structure.enabled=Y 일 때). employee_dept(DEPT) 변경은 이 경로에 영향 없음.

인사/조직 관련 화면
- 임직원 화면([employee.js](../../../../../platform-hmp/feature-employee/src/main/resources/pages/organization/employee.js))의 겸직/파견 탭도 같은 /employee-dept/* API 를 쓴다([EmployeeDeptController.java:41-87](../../../../../platform-hmp/feature-employee/src/main/java/hmplus/framework/employee/controller/EmployeeDeptController.java#L41-L87)). 두 화면에서 저장한 값이 그대로 보인다. 탭 화면의 상세 동작은 미확인([employee.js:102-121](../../../../../platform-hmp/feature-employee/src/main/resources/pages/organization/employee.js#L102-L121) 만 확인: 복합 PK·assign_type CHECK 설명).
- COB00·COA04 에서 저장한 DISPATCH 아닌 CONCURRENT 행은 임직원 화면 탭에서 assign_type 편집으로 DISPATCH 로 바뀔 수 있다(updateDept 가 assign_type 을 갱신, :660). 이 경우 두 화면에서 사라진다.

### 2.3 참고 — 두 겸직 화면이 의존하는 dept 속성(속성을 바꿀 때의 영향)

| 의존 속성 | 영향 | 근거 |
|---|---|---|
| dept.location_type | COB00/COA04 부서 후보 목록 필터와 HO_SITE_DIV(B/H) 표시, RULE 의 본사/현장 판정(ERP site.model=DEPT), 헤더 목록 정렬 순위(현장 겸직은 뒤) | [erp-co-deptCriteriaCrent.xml:8-15](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCriteriaCrent.xml#L8-L15) · [DeptLocationTypeConditionResolver.java:95-114](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/permission/rule/DeptLocationTypeConditionResolver.java#L95-L114) · [LoginServiceImpl.java:1314](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/auth/LoginServiceImpl.java#L1314) |
| dept.use_yn | 본사 부서는 use_yn='Y' 만 겸직 후보. 이미 만든 겸직 행·RULE 판정·헤더 목록은 use_yn 을 보지 않음 | [erp-co-deptCriteriaCrent.xml:13-14](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCriteriaCrent.xml#L13-L14) · [DeptRepositoryImpl.java:27-30](../../../../../platform-hmp/feature-org-dept/src/main/java/hmplus/framework/org/dept/repository/DeptRepositoryImpl.java#L27-L30) |
| dept.company_id | 법인별 미선택 목록 필터, 데이터 범위 COMPANY 해석 | [erp-co-deptCrent.xml:70](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-co-deptCrent.xml#L70) · [DeptOrgScopeProvider.java:51-61](../../../../../platform-hmp/feature-org-dept/src/main/java/hmplus/framework/org/dept/provider/DeptOrgScopeProvider.java#L51-L61), :108-115 |

### 2.4 변경 유형별 영향표 — home_service_rule 추가·수정 (COB07)

홈 결정 순서 (HomeServiceServiceImpl.resolve :79-102)
1. 개인 선택 user_dashboard.home_service_id — 지금도 권한이 있을 때(isUsable)만
2. home_service_rule 중 use_yn='Y' 를 priority 내림차순(동순위 rule_id 오름차순) — 조건이 맞고 isUsable 인 첫 규칙
3. 없으면 core 가 채널 프로필 홈 → 배포 모듈 홈 → 시스템 홈 순으로 폴백 ([LocalPageContextProvider.java:381-395](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/provider/LocalPageContextProvider.java#L381-L395))

조건(match_condition) 판정 — [MatchCondition.java:43-91](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/MatchCondition.java#L43-L91)
- 키 안의 값은 OR, 키끼리는 AND, 비거나 없는 키는 통과. 모르는 키는 무시(저장 시 CONDITION_KEYS 밖 키는 거절: [HomeServiceServiceImpl.java:366-382](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L366-L382)).
- userIds = 로그인 사용자 user_id(로그인 ID 아님), deptIds = 컨텍스트의 현재 부서(currentDeptId, 로그인 때 고른 조직이 DEPT 일 때), roleIds = 활성 역할 목록(고른 조직의 부여 역할 + COMMON), userTypes, mode(DESKTOP/PHONE) 등.
- AccessContext 조립: [LocalPageContextProvider.java:1612-1628](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/provider/LocalPageContextProvider.java#L1612-L1628) (deptId = uc.getCurrentDeptId(), roleIds = uc.getRoleIds()).
- 조건이 없는 규칙(match_condition null)은 전원에게 맞는다. COB07 화면은 세 칸이 모두 비면 use_yn='N' 자리 행으로 저장해 이를 막는다(:245-246). 직접 rule-save(홈 화면 규칙 화면)에서는 조건 없는 규칙이 가능(compact 가 null 로 저장 :384-394).

| 변경 유형 | 즉시 영향 | 지연(재로그인·재계산) 영향 | 영향받는 프로그램/코드(파일:줄) | 확인 근거 |
|---|---|---|---|---|
| 규칙 추가 (deptIds 지정) | 저장 즉시 DB 반영, COB07 목록 재조회에 나타남. 해당 부서를 현재 부서로 가진 접속자의 홈 후보가 됨 | 이미 로그인한 사용자: 세션 캐시 CTX_BASE 에 홈이 실려 있어 재로그인, 헤더 조직 전환, 언어 전환, 설정 세대 변경 전에는 변하지 않음. 규칙 저장은 다른 사용자 세션을 비우지 않음 | 저장: [HomeServiceController.java:111-122](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/controller/HomeServiceController.java#L111-L122) · [HomeServiceServiceImpl.java:213-274](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L213-L274)<br>판정: [HomeServiceServiceImpl.java:79-102](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L79-L102) · [MatchCondition.java:58-60](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/MatchCondition.java#L58-L60)<br>캐시: [LocalPageContextProvider.java:1603-1631](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/provider/LocalPageContextProvider.java#L1603-L1631) · [RoleController.java:130](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/controller/RoleController.java#L130) | 코드 판독 + [dashboard-auth.js:6](../../../../../platform-hmp/feature-personal/src/main/resources/pages/dashboard/dashboard-auth.js#L6) 안내문 |
| 규칙 추가 (roleIds 지정) | 위와 동일. 활성 역할은 로그인 때 고른 조직의 역할이므로 같은 사용자도 조직(부서)을 바꾸면 홈 판정 결과가 달라질 수 있음 | RULE 재계산으로 역할이 바뀐 사용자는 재로그인·조직 전환 뒤에 roleIds 에 반영 | [MatchCondition.java:55-57](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/MatchCondition.java#L55-L57) · [LoginServiceImpl.java:885-908](../../../../../platform-hmp/core/src/main/java/hmplus/framework/core/auth/LoginServiceImpl.java#L885-L908)(activeRoleIds = 고른 조직 부여 + COMMON) | 코드 판독 |
| 규칙 추가 (userIds 지정) | 위와 동일(priority 30, 사용자 지정 최우선) | 위와 동일 | [HomeServiceServiceImpl.java:182](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L182), :247 | 코드 판독 |
| 규칙 수정 (service_id 변경) | 새 서비스가 존재하고(FOLDER/SECTION 아님) 사용자가 그 서비스 권한을 가져야 홈으로 채택. 권한 없으면 다음 규칙으로 넘어가 최종적으로 시스템 홈 | 위와 동일 | 검증: [HomeServiceServiceImpl.java:233-237](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L233-L237) · 판정: isUsable :106-115(서비스 use_yn='Y' + 활성 역할의 role_service 접근) | 코드 판독 |
| priority 변경 | 같은 사용자에게 여러 규칙이 맞을 때 승자가 바뀜. COB07 화면은 priority 를 노출하지 않고 U=30·D/R=20 고정으로 덮어씀(수정 시 직접 설정한 값이 초기화) | 위와 동일 | [HomeServiceServiceImpl.java:181-182](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L181-L182), :253-273(rule.setPriority(priority) 가 매 저장마다 덮어씀) | 코드 판독 |
| use_yn 변경 | 'N' 이면 resolve 대상에서 제외(findBy...UseYn(systemId,"Y")). COB07 화면에서 U/D/R 모두 사용 안 함으로 두는 UI 는 없고, 세 칸을 비우면 자리 행이 use_yn N | 위와 동일 | [HomeServiceServiceImpl.java:90](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L90), :245-246, :270 | 코드 판독 |
| 규칙 삭제 (COB07 행 삭제) | U·D·R 3개 규칙 모두 삭제. 레벨 3 필요 | 위와 동일 | [HomeServiceServiceImpl.java:215-221](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L215-L221) · [HomeServiceController.java:115-119](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/controller/HomeServiceController.java#L115-L119) | 코드 판독 |

대응 서비스 존재 요건 (db_dashBoard*)
- 저장 시: HMP.service(system_id=ERP) 에 해당 service_id 행이 있어야 하며 FOLDER/SECTION 이 아니어야 한다([HomeServiceServiceImpl.java:233-237](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L233-L237), :130-133). use_yn 은 저장 단계에서 보지 않는다.
- 판정 시: 서비스 use_yn='Y' + 사용자의 활성 역할 중 하나가 role_service 접근(hasRoleServiceAccess)을 가져야 한다(:106-115).
- 실데이터: ERP 에 db_dashBoard 로 시작하는 서비스는 db_dashBoardCS 1건(SCREEN, use_yn Y, is_menu Y). erp-h pages/co 에 dashBoardCM·FI·Hr·SM·Site 등 JS 는 있으나 해당 서비스 행이 DB 에 없어 COB07 에서 지정하면 NOT_FOUND 로 거절된다(erp [2026-11-09-home-service-rule-cob07-mssql.sql](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/db/module/erp/upgrade/2026-11-09-home-service-rule-cob07-mssql.sql) 헤더 주석도 db_dashBoardQs 등 미포함 서술). db_dashBoardCS 의 role_service: CS_ADMIN·CS_MNG_01·CS_MNG_02·CS_VIEW_01·group_dev (모두 레벨 1).
- 따라서 db_dashBoardCS 규칙에 deptIds 로 부서를 지정해도, 그 부서 사용자 중 위 5개 역할 중 하나를 활성 조직에서 갖지 않으면 홈으로 채택되지 않는다.

영향받는 사용자 범위
- 규칙 하나가 영향을 주는 대상 = 조건에 맞는 모든 로그인 사용자(system_id ERP 전체, tenant 범위). 변경은 해당 시스템 규칙에만 영향(saveRule 은 systemId 를 요청자 시스템으로 강제: [HomeServiceController.java:76-78](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/controller/HomeServiceController.java#L76-L78)).
- 다른 시스템 영향: 같은 match 판정 엔진(MatchCondition)을 portal_template 이 공유([MatchCondition.java](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/MatchCondition.java) 주석 :20-27). 규칙 추가·수정은 포털 템플릿에 영향 없음. MatchCondition 키 자체를 바꾸는 코드 변경은 포털 템플릿에도 영향. erp-h 내 home_service_rule 참조는 시드 SQL(2026-11-09-home-service-rule-cob07-*.sql)뿐이고 Java·JS 소비처는 없다(Grep 확인).
- 부서(deptIds)는 employee_dept 겸직과 연동된다: 사용자가 겸직 부서를 헤더에서 고르면 currentDeptId 가 그 부서가 되어 그 부서를 deptIds 에 가진 규칙이 적용된다(COB00/COA04 의 겸직 변경이 COB07 규칙 적용 대상을 바꾸는 간접 경로).

### 2.5 COB07 화면에 보이지 않는 규칙

- ERP_DSBD_CS(db_dashBoardCS, priority 30, deptIds HS1930·HS1430)는 rule_id 가 DSBD_<n>_<U|D|R> 패턴이 아니라 dashboardAuthList 에서 걸러져 COB07 목록에 나타나지 않는다([HomeServiceServiceImpl.java:180](../../../../../platform-hmp/feature-personal/src/main/java/hmplus/framework/personal/service/HomeServiceServiceImpl.java#L180), :190-191). 홈 판정(resolve)은 패턴과 무관하게 모든 use_yn='Y' 규칙을 읽는다(:90).
- 같은 부서 HS1430 에 DSBD_8_D(priority 20, rule_name 하자, 같은 서비스)가 있어 ERP_DSBD_CS 가 먼저 이긴다. COB07 에서 DSBD_8 행의 부서를 바꾸거나 삭제해도 ERP_DSBD_CS 때문에 HS1430 사용자의 홈은 바뀌지 않는다.
- DSBD_8 은 D 칸만 있고 U·R 규칙 행은 없다(DB).

---

## 3. 실데이터 현황 (건수만, DB 조회 기준 · MCP 가 사용자·테넌트 범위 필터를 적용할 수 있어 전수 여부는 미확인)

- employee_dept 전체 5행: CONCURRENT 2행(오늘 기준 종료일 있는 활성 1 · 종료 1) / DISPATCH 3행(종료일 없음). 시작일이 미래인 행 0. 5행 모두 SITE 부서 대상(조인 5/5).
- employee_dept 중 hmp_user 와 employee_id 로 연결되는 행: 0건. 즉 현재 데이터로는 겸직 변경이 어떤 계정의 로그인·RULE 에도 영향을 주는 사례가 없다(조회 범위 한정).
- home_service_rule 2행: ERP_DSBD_CS(use_yn Y, priority 30) · DSBD_8_D(use_yn Y, priority 20). user_dashboard 개인 홈 선택 0건.
- 관련 마스터: employee 33건, hmp_user 17건(직원ID 보유 8건), user_company(MAIN) 6건, ERP user_role 148건. dept 1,930건(SITE 1,602). 
- RULE 역할(ERP): 10010(COMPANY=HEAD_OFFICE), 10020(COMPANY=SITE), group_dev(조건 없음 → 자동 부여 대상 아님). RULE 로 부여된 user_role: 10010 DEPT 3건·10020 DEPT 2건(모두 종료일 없음).
- 서비스 role_service: COA04·COB00·COB07 각 2행(group_dev 레벨 2, SYS_ADMIN 레벨 3).

---

## 4. 확인하지 못한 것 (미확인)

- 실제 브라우저·로그인 동작: 헤더 부서 Select 의 갱신 시점, 겸직 추가 직후 기존 세션에서의 표시 여부(화면 셸 코드 [vue/shell/compact/header.js](../../../../../platform-hmp/core/src/main/resources/static/js/vue/shell/compact/header.js) 미열람).
- ROLE_RULE_SYNC·ROLE_EXPIRY 스케줄러의 현재 use_yn(scheduler 표 미조회).
- 만료·회수된 user_role 이 이미 로그인한 세션에서 언제부터 무효가 되는지(요청별 권한 검증 방식).
- [erp-common-siteStaff.xml](../../../../../../hmp202061112-herp/products-erp-h/app/src/main/resources/mybatis/mapper/erp-common-siteStaff.xml) 쿼리의 기간 조건 전체(앞 30행만 확인).
- /usr/setGrd_DeptCrent·/usr/setGrd_DeptCriteriaCrent(UsrAsisController) 의 실제 호출자 존재 여부.
- program COB07(program_path dashboard/home-service-rule)의 사용처.
- 설계서 53 의 "employee_dept assign_type PRIMARY" 서술과 DDL CHECK(CONCURRENT·DISPATCH) 불일치의 설계 의도(구현은 CHECK 대로 PRIMARY 행을 만들 수 없음).
- COB00 STR_DT 편집 시 서버 실패 여부(해석, 미실행).
