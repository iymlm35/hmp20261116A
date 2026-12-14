/**
 * contract26 — contract26(유형 GRID2_FORM 마스터 그리드 + 상세 폼 + 디테일 그리드 · 마스터 선택 → 폼 표시 · 디테일 조회 · 두 그리드 저장)
 * 틀: erp docs/dev-guide/templates/pages/zz-sample-grid2Form.js · 생성 마법사 2026-12-11 · 마스터 TSOC_CONTRACT(계약정보) · 디테일 TSOC_CHG_CONTRACT(변경계약정보 · SIT_CD · DGR_CONT_SEQ → SIT_CD · DGR_CONT_SEQ)
 * 서버: /sob/getGrd_Contract26 · /sob/setFrm_Contract26(계약정보 폼 저장 · SP PSOC_CONTRACT_S) · /sob/getGrd_Contract26Dtl · /sob/setGrd_Contract26Dtl
 * 폼 구조: 선택 행 → (복사 gfnCopySheet2Form) → currDetails → (폼 값 전송) → SP 저장 → 재조회. 변경 감지는 currDetails(ui.dirty)에 한정 · 다른 행 선택 전 WRN002 확인
 * 저장 순서: 폼 변경이 있으면 폼(SP) → 디테일 변경이 있으면 디테일 → 재조회(디테일 추가는 저장된 마스터에서만)
 *
 * @see 작업기준서 docs/work/so/00-작업기준서.md
 */
({
    /****************************************************************************
     * pageProps — 화면 속성(title · searchOnLoad 등 · 미저장 확인은 정책 CONFIG unsaved.confirm)
     ****************************************************************************/
    title: labels.CONTRACT26_TITLE,
    dirtyCheck: true,   // GridPanel·SearchBar guard(WRN002 · WRN001)가 hasPendingChanges 를 부른다
    searchOnLoad: false,

    /****************************************************************************
     * Define — require · define(쓰지 않으면 비워 둠)
     ****************************************************************************/
    define: {
        // 폼(currDetails)에 싣는 선택 행 칸(UPPER_SNAKE) — AS-IS gfnCopySheet2Form(sheet, frmDtl): 폼 칸 이름과 같은 시트 칸만 복사
        FORM_FIELDS: [
            'CORP_CD', 'SIT_CD', 'SIT_NM', 'DGR_CONT_SEQ', 'CHG_CONT_SEQ', 'CONT_NO', 'CONT_NM', 'CONT_DIV', 'CONT_DT', 'CONT_PRGS_STATS',
            'SCNST_DT', 'CCNST_DT', 'CCNST_EM_DT', 'DMST_SIT_YN', 'LM_YN', 'CONT_TP', 'OCO_SKAT_RT', 'OTHCO_SKAT_RT', 'TXTN_RT', 'CTP_DIV',
            'PUB_PVT_DIV', 'DLY_CMPS_RT', 'SCNT_YN', 'STAMPTX_DT', 'STAMPTX_AMT', 'KISCON_ID', 'TOT_AFCHG_SCNST_DT', 'TOT_AFCHG_CCNST_DT',
            'REG_DT', 'ZPCD', 'ADDR1', 'ADDR2', 'BILCLT_TRMS', 'MAIN_MNG_MATT', 'NEW_OPN_YN', 'CSH_CONV_CD', 'KEY',
            'CONT_AMT', 'SPLPRC_AMT', 'VAT', 'TXFRE_AMT', 'OCO_CONT_AMT', 'OCO_SPLPRC_AMT', 'OCO_VAT', 'OCO_TXFRE_AMT',
            'OTHCO_CONT_AMT', 'OTHCO_SPLPRC_AMT', 'OTHCO_VAT', 'OTHCO_TXFRE_AMT',
            'TOT_CONT_AMT', 'TOT_SPLPRC_AMT', 'TOT_VAT', 'TOT_TXFRE_AMT', 'TOT_OCO_CONT_AMT', 'TOT_OCO_SPLPRC_AMT', 'TOT_OCO_VAT', 'TOT_OCO_TXFRE_AMT',
            'TOT_OTHCO_CONT_AMT', 'TOT_OTHCO_SPLPRC_AMT', 'TOT_OTHCO_VAT', 'TOT_OTHCO_TXFRE_AMT'
        ],
        // 금액 칸 접두(차수 '' · 총차 'TOT_') 별 편집 가능 칸 — 공급가·부가세·면세 + 당사 공급가·부가세·면세
        AMT_BASE: ['SPLPRC_AMT', 'VAT', 'TXFRE_AMT']
    },

    /****************************************************************************
     * ViewModel — 조회 조건 · Store · 화면 데이터
     ****************************************************************************/
    viewModel: {
        search: {
            CONT_NM: '',                             // TSOC_CONTRACT.CONT_NM 계약명
            CORP_CD: '',                             // TSOC_CONTRACT.CORP_CD 법인코드
            CONT_DIV: '',                            // TSOC_CONTRACT.CONT_DIV 계약구분
            CHK_FINAL: '0',                          // 최종차수만표시
            CHK_ALL: '1'                             // 종료계약포함
        },
        masterStore: {
            fields: [
                'SIT_CD',                                       // TSOC_CONTRACT.SIT_CD 현장코드
                'DGR_CONT_SEQ',                                 // TSOC_CONTRACT.DGR_CONT_SEQ 차수계약순번
                'CORP_CD',                                      // TSOC_CONTRACT.CORP_CD 법인코드
                'CONT_NM',                                      // TSOC_CONTRACT.CONT_NM 계약명
                'SIT_NM',                                       // TSOC_CONTRACT.SIT_NM 현장명
                'CONT_DIV',                                     // TSOC_CONTRACT.CONT_DIV 계약구분
                'CTP_DIV',                                      // TSOC_CONTRACT.CTP_DIV 공종구분
                'CONT_DT',                                      // TSOC_CONTRACT.CONT_DT 계약일자
                'SCNST_DT',                                     // TSOC_CONTRACT.SCNST_DT 착공일자
                'CCNST_DT',                                     // TSOC_CONTRACT.CCNST_DT 준공일자
                'CCNST_EM_DT',                                  // TSOC_CONTRACT.CCNST_EM_DT 준공검사일자
                { name: 'CONT_AMT', type: 'number' },           // TSOC_CONTRACT.CONT_AMT 계약금액
                { name: 'SPLPRC_AMT', type: 'number' },         // TSOC_CONTRACT.SPLPRC_AMT 공급가액
                { name: 'VAT', type: 'number' },                // TSOC_CONTRACT.VAT 부가세액
                { name: 'TXFRE_AMT', type: 'number' },          // TSOC_CONTRACT.TXFRE_AMT 비과세금액
                { name: 'TXTN_RT', type: 'number' },            // TSOC_CONTRACT.TXTN_RT 과세비율
                'LM_YN',                                        // TSOC_CONTRACT.LM_YN 주간사여부
                { name: 'OCO_SKAT_RT', type: 'number' },        // TSOC_CONTRACT.OCO_SKAT_RT 당사지분비율
                { name: 'OCO_CONT_AMT', type: 'number' },       // TSOC_CONTRACT.OCO_CONT_AMT 당사계약금액
                { name: 'OCO_SPLPRC_AMT', type: 'number' },     // TSOC_CONTRACT.OCO_SPLPRC_AMT 당사공급가액
                { name: 'OCO_VAT', type: 'number' },            // TSOC_CONTRACT.OCO_VAT 당사부가세액
                { name: 'OCO_TXFRE_AMT', type: 'number' },      // TSOC_CONTRACT.OCO_TXFRE_AMT 당사비과세금액
                { name: 'OTHCO_SKAT_RT', type: 'number' },      // TSOC_CONTRACT.OTHCO_SKAT_RT 타사지분비율
                { name: 'OTHCO_CONT_AMT', type: 'number' },     // TSOC_CONTRACT.OTHCO_CONT_AMT 타사계약금액
                { name: 'OTHCO_SPLPRC_AMT', type: 'number' },   // TSOC_CONTRACT.OTHCO_SPLPRC_AMT 타사공급가액
                { name: 'OTHCO_VAT', type: 'number' },          // TSOC_CONTRACT.OTHCO_VAT 타사부가세액
                { name: 'OTHCO_TXFRE_AMT', type: 'number' },    // TSOC_CONTRACT.OTHCO_TXFRE_AMT 타사비과세금액
                { name: 'DLY_CMPS_RT', type: 'number' },        // TSOC_CONTRACT.DLY_CMPS_RT 지체보상비율
                'PUB_PVT_DIV',                                  // TSOC_CONTRACT.PUB_PVT_DIV 공공민간구분
                'DMST_SIT_YN',                                  // TSOC_CONTRACT.DMST_SIT_YN 공동도급여부
                'SCNT_YN',                                      // TSOC_CONTRACT.SCNT_YN 하도급여부(하도급:1)
                'ZPCD',                                         // TSOC_CONTRACT.ZPCD 우편번호
                'ADDR1',                                        // TSOC_CONTRACT.ADDR1 주소1
                'ADDR2',                                        // TSOC_CONTRACT.ADDR2 주소2
                'MAIN_MNG_MATT',                                // TSOC_CONTRACT.MAIN_MNG_MATT 주요관리사항
                'BILCLT_TRMS',                                  // TSOC_CONTRACT.BILCLT_TRMS 수금조건
                'NEW_OPN_YN',                                   // TSOC_CONTRACT.NEW_OPN_YN 신규개설여부
                'FNL_DGR_YN',                                   // TSOC_CONTRACT.FNL_DGR_YN 최종차수여부
                'CONT_PRGS_STATS',                              // TSOC_CONTRACT.CONT_PRGS_STATS 계약진행상태
                'CONT_FIX',                                     // TSOC_CONTRACT.CONT_FIX 계약확정여부(0)
                'STAMPTX_DT',                                   // TSOC_CONTRACT.STAMPTX_DT 인지세납부일자
                { name: 'STAMPTX_AMT', type: 'number' },        // TSOC_CONTRACT.STAMPTX_AMT 인지세납부금액
                'ATFL_GRP',                                     // TSOC_CONTRACT.ATFL_GRP 첨부파일그룹
                'KISCON_ID',                                    // TSOC_CONTRACT.KISCON_ID 키스콘ID
                'REG_DT',                                       // TSOC_CONTRACT.REG_DT 등록일자
                'CONT_TP',                                      // TSOC_CONTRACT.CONT_TP 계약유형(SOC006)
                'APRV_NO',                                      // TSOC_CONTRACT.APRV_NO 승인번호
                'CSH_CONV_CD',                                  // TSOC_CONTRACT.CSH_CONV_CD
                'CONT_NO',                                      // 계약번호(= 현장코드 · 조회 SP 가 줌)
                'CHG_CONT_SEQ',                                 // 변경계약순번(조회 SP 가 줌)
                { name: 'TOT_CONT_AMT', type: 'number' },           // 총차 계약금액
                { name: 'TOT_SPLPRC_AMT', type: 'number' },         // 총차 공급가액
                { name: 'TOT_VAT', type: 'number' },                // 총차 부가세액
                { name: 'TOT_TXFRE_AMT', type: 'number' },          // 총차 비과세금액
                { name: 'TOT_OCO_CONT_AMT', type: 'number' },       // 총차 당사계약금액
                { name: 'TOT_OCO_SPLPRC_AMT', type: 'number' },     // 총차 당사공급가액
                { name: 'TOT_OCO_VAT', type: 'number' },            // 총차 당사부가세액
                { name: 'TOT_OCO_TXFRE_AMT', type: 'number' },      // 총차 당사비과세금액
                { name: 'TOT_OTHCO_CONT_AMT', type: 'number' },     // 총차 타사계약금액
                { name: 'TOT_OTHCO_SPLPRC_AMT', type: 'number' },   // 총차 타사공급가액
                { name: 'TOT_OTHCO_VAT', type: 'number' },          // 총차 타사부가세액
                { name: 'TOT_OTHCO_TXFRE_AMT', type: 'number' },    // 총차 타사비과세금액
                'TOT_AFCHG_SCNST_DT',                           // 총착공일자
                'TOT_AFCHG_CCNST_DT',                           // 총준공일자
                'APRV_STATS',                                   // 결재상태(1010 상신 · 1030 진행 · 3010 완료 = 잠금)
                'GW_CTL_YN',                                    // 결재통제여부
                'KEY',                                          // 그리드 선택 복원용(현장+차수+변경 · 조회 SP 가 줌)
            ],
            defaults: { CONT_AMT: 0, SPLPRC_AMT: 0, VAT: 0, TXFRE_AMT: 0, TXTN_RT: 0, LM_YN: 'Y', DMST_SIT_YN: 'Y', SCNT_YN: 'Y', NEW_OPN_YN: 'Y', FNL_DGR_YN: 'Y' },
            data: []
        },
        masterSel: null,                   // 선택 행(그리드)
        currDetails: {},                   // 선택 행 복사본 = 폼 모델(AS-IS gfnCopySheet2Form · 폼 변경 감지 대상)
        ui: { dirty: false },              // 폼(currDetails)을 고쳤다(AS-IS frmDtl changed)
        // 선택 행이 저장 전 신규 행인가 — 키 칸은 신규 행에서만 입력 · 디테일 추가 막음
        isMasterNew: { get: function (data) { return !!data.masterSel && data.masterSel.rowStatus === 'C'; } },
        detailStore: {
            guard: 'masterSel',
            fields: [
                'SIT_CD',                                         // TSOC_CHG_CONTRACT.SIT_CD 현장코드
                'DGR_CONT_SEQ',                                   // TSOC_CHG_CONTRACT.DGR_CONT_SEQ 차수계약순번
                'CHG_CONT_SEQ',                                   // TSOC_CHG_CONTRACT.CHG_CONT_SEQ 변경계약순번
                'CORP_CD',                                        // TSOC_CHG_CONTRACT.CORP_CD 법인코드
                'CHG_CONT_DT',                                    // TSOC_CHG_CONTRACT.CHG_CONT_DT 변경계약일자
                'BFCHG_CCNST_DT',                                 // TSOC_CHG_CONTRACT.BFCHG_CCNST_DT 변경전준공일자
                'AFCHG_CCNST_DT',                                 // TSOC_CHG_CONTRACT.AFCHG_CCNST_DT 변경후준공일자
                { name: 'AFCHG_SKAT_RT', type: 'number' },        // TSOC_CHG_CONTRACT.AFCHG_SKAT_RT 변경후지분비율
                { name: 'AFCHG_TXTN_RT', type: 'number' },        // TSOC_CHG_CONTRACT.AFCHG_TXTN_RT 변경후과세비율
                { name: 'BFCHG_CONT_AMT', type: 'number' },       // TSOC_CHG_CONTRACT.BFCHG_CONT_AMT 변경전계약금액
                { name: 'BFCHG_SPLPRC_AMT', type: 'number' },     // TSOC_CHG_CONTRACT.BFCHG_SPLPRC_AMT 변경전공급가액
                { name: 'BFCHG_VAT', type: 'number' },            // TSOC_CHG_CONTRACT.BFCHG_VAT 변경전부가세액
                { name: 'BFCHG_TXFRE_AMT', type: 'number' },      // TSOC_CHG_CONTRACT.BFCHG_TXFRE_AMT 변경전비과세금액
                'BFCHG_BILCLT_TRMS',                              // TSOC_CHG_CONTRACT.BFCHG_BILCLT_TRMS 변경전수금조건
                { name: 'CHG_CONT_AMT', type: 'number' },         // TSOC_CHG_CONTRACT.CHG_CONT_AMT 변경계약금액
                { name: 'CHG_SPLPRC_AMT', type: 'number' },       // TSOC_CHG_CONTRACT.CHG_SPLPRC_AMT 변경공급가액
                { name: 'CHG_VAT', type: 'number' },              // TSOC_CHG_CONTRACT.CHG_VAT 변경부가세액
                { name: 'CHG_TXFRE_AMT', type: 'number' },        // TSOC_CHG_CONTRACT.CHG_TXFRE_AMT 변경비과세금액
                'AFCHG_BILCLT_TRMS',                              // TSOC_CHG_CONTRACT.AFCHG_BILCLT_TRMS 수금조건
                { name: 'OCO_BFCHG_CONT_AMT', type: 'number' },   // TSOC_CHG_CONTRACT.OCO_BFCHG_CONT_AMT 당사변경전계약금액
                { name: 'OCO_BFCHG_SPLPRC_AMT', type: 'number' }, // TSOC_CHG_CONTRACT.OCO_BFCHG_SPLPRC_AMT 당사변경전공급가액
                { name: 'OCO_BFCHG_VAT', type: 'number' },        // TSOC_CHG_CONTRACT.OCO_BFCHG_VAT 당사변경전부가세액
                { name: 'OCO_BFCHG_TXFRE_AMT', type: 'number' },  // TSOC_CHG_CONTRACT.OCO_BFCHG_TXFRE_AMT 당사변경전비과세금액
                { name: 'OCO_CHG_CONT_AMT', type: 'number' },     // TSOC_CHG_CONTRACT.OCO_CHG_CONT_AMT 당사변경계약금액
                { name: 'OCO_CHG_SPLPRC_AMT', type: 'number' },   // TSOC_CHG_CONTRACT.OCO_CHG_SPLPRC_AMT 당사변경공급가액
                { name: 'OCO_CHG_VAT', type: 'number' },          // TSOC_CHG_CONTRACT.OCO_CHG_VAT 당사변경부가세액
                { name: 'OCO_CHG_TXFRE_AMT', type: 'number' },    // TSOC_CHG_CONTRACT.OCO_CHG_TXFRE_AMT 당사변경비과세금액
                'CHG_CONT_PRGS_STATS',                            // TSOC_CHG_CONTRACT.CHG_CONT_PRGS_STATS 변경계약진행상태
                'FNL_CHG_DGR_YN',                                 // TSOC_CHG_CONTRACT.FNL_CHG_DGR_YN 최종변경차수여부
                'CONT_FIX',                                       // TSOC_CHG_CONTRACT.CONT_FIX 계약완료(0)
                'RMKS',                                           // TSOC_CHG_CONTRACT.RMKS 비고
                'BFCHG_SCNST_DT',                                 // TSOC_CHG_CONTRACT.BFCHG_SCNST_DT 변경전착공일자
                'AFCHG_SCNST_DT',                                 // TSOC_CHG_CONTRACT.AFCHG_SCNST_DT 변경후착공일자
                'APRV_NO',                                        // TSOC_CHG_CONTRACT.APRV_NO 승인번호
            ],
            defaults: { AFCHG_SKAT_RT: 0, AFCHG_TXTN_RT: 0, BFCHG_CONT_AMT: 0, BFCHG_SPLPRC_AMT: 0, BFCHG_VAT: 0, BFCHG_TXFRE_AMT: 0, FNL_CHG_DGR_YN: 'Y', SIT_CD: '{masterSel.SIT_CD}', DGR_CONT_SEQ: '{masterSel.DGR_CONT_SEQ}' },
            data: []
        },
          detailSel: null
        , activeTab : 0
    },

    /****************************************************************************
     * Watch & Computed — 값 변화 감시(쓰지 않으면 비워 둠)
     ****************************************************************************/
    watch: {
        // 마스터 행이 바뀌면 폼에 복사(AS-IS onDebounceRowChange) · 디테일 조회 · 신규 마스터는 디테일 없음
        masterSel: function (row) {
            page.fillDetails(row);
            if (!row || app.isEmpty(row.SIT_CD) || row.rowStatus === 'C') { vm.detailStore.clear(); return; }
            page.loadDetail(row);
        }
    },

    /****************************************************************************
     * Lifecycle — onInit · onLoad(쓰지 않으면 비워 둠)
     ****************************************************************************/

    /****************************************************************************
     * Events — 버튼 · 그리드 · 입력 이벤트
     ****************************************************************************/
    events: {
        /**
         * 마스터 조회 — TitleBar 조회 · SearchBar Enter · 열림 자동 조회(디테일은 마스터 선택 watch 가 다시 채움).
         *
         * @returns {Promise} 조회 결과
         */
        onSearch: function () {
            return page.loadMaster();
        },
        /**
         * 저장 — TitleBar 저장 · 탭 [저장] 공용 흐름(page.saveDetails).
         *
         * @returns {Promise|undefined} 저장 결과
         */
        onSave: function () {
            return page.saveDetails();
        },
        onSaveDtl: function () {
            return page.saveDetails();
        },
    },

    /****************************************************************************
     * Methods — 화면 안 공용 함수(쓰지 않으면 비워 둠)
     ****************************************************************************/
    methods: {
        /**
         * 마스터 조회 — 디테일을 비운 뒤 적재(조회 · 저장 뒤 재조회 공용).
         *
         * @returns {Promise} 조회 결과
         */
        loadMaster: function () {
            vm.detailStore.clear();
            return app.post('/sob/getGrd_Contract26', 'search', 'masterStore');
        },
        /**
         * 디테일 조회.
         *
         * @param {*} key 마스터 키(SIT_CD · DGR_CONT_SEQ)
         * @returns {Promise} 조회 결과
         */
        loadDetail: function (key) {
            return app.post('/sob/getGrd_Contract26Dtl', { SIT_CD: key.SIT_CD, DGR_CONT_SEQ: key.DGR_CONT_SEQ }, 'detailStore');
        },

        // ---- 폼(currDetails) — contract.js 의 dtl 과 같은 구조 ----
        num: function (v) {
            var n = parseFloat(String(v == null ? '' : v).replace(/,/g, ''));
            return isNaN(n) ? 0 : n;
        },
        // 결재 통제 — 1010 상신 · 1030 진행 · 3010 완료
        rowLocked: function () {
            var r = vm.getData('masterSel');
            return !!r && (r.APRV_STATS === '1010' || r.APRV_STATS === '1030' || r.APRV_STATS === '3010');
        },
        hasRow: function () { var r = vm.getData('masterSel'); return !!r && r.rowStatus !== 'C'; },
        // 폼 편집: 결재 통제가 아니고 계약미완료
        canEditRow: function () {
            var r = vm.getData('masterSel');
            return page.hasRow() && !page.rowLocked() && String(r.CONT_FIX) === '0';
        },
        formLocked: function () { var r = vm.getData('masterSel'); return !((!!r && r.rowStatus === 'C') || page.canEditRow()); },
        // 일반공사(CONT_DIV=10)는 총차 칸 잠금(AS-IS $("input[name^='TOT']") readonly)
        totLocked: function () { return page.formLocked() || vm.getData('currDetails.CONT_DIV') === '10'; },
        blankDetails: function () {
            var d = {};
            page.define.FORM_FIELDS.forEach(function (f) { d[f] = ''; });
            return d;
        },
        // AS-IS gfnCopySheet2Form(ibSheet1, frmDtl) — 선택 행에서 폼 칸 이름과 같은 값만 복사 · 행 없음/신규 행은 빈 폼
        fillDetails: function (row) {
            var d = page.blankDetails();
            if (row && row.rowStatus !== 'C') {
                page.define.FORM_FIELDS.forEach(function (f) { if (row[f] != null) { d[f] = row[f]; } });
            }
            vm.setData('currDetails', d);
            vm.setData('ui.dirty', false);
        },
        // GridPanel guard(행 이동 전 WRN002) · SearchBar guard(조회 전 WRN001)가 부르는 미저장 판정 — 기본(store·FormPanel)이 아니라 화면 판정 hasChange 를 쓴다
        hasPendingChanges: function () {
            return page.hasChange();
        },
        // 미저장 변경 — 폼(currDetails)만 본다(탭 그리드·스토어 변경은 넣지 않는다)
        hasChange: function () {
            return !!vm.getData('ui.dirty');
        },

        // ---- 폼 칸 변경(Field @change) — 값 반영 뒤 자동계산 ----
        // Field @change 페이로드의 칸 이름 — { value, name, field: { name } }
        fieldName: function (a) {
            if (!a) { return null; }
            return a.name || (a.field && (a.field.name || (typeof a.field === 'string' ? a.field : null))) || null;
        },
        onDtlPlain: function (a) {
            var f = page.fieldName(a);
            if (!f || page.formLocked()) { return; }
            vm.setData('currDetails.' + f, a.value);
            vm.setData('ui.dirty', true);
            if (f === 'OCO_SKAT_RT') { page.onSkatRt(); }   // 당사 지분율 변경
            if (f === 'ZPCD' && !vm.getData('ui.zipBusy')) {   // 우편번호를 직접 고치면 주소1·2 비움
                vm.setData('currDetails.ADDR1', '');
                vm.setData('currDetails.ADDR2', '');
            }
        },
        onDtlChange: function (a) {
            var f = page.fieldName(a);
            if (!f || page.formLocked()) { return; }
            vm.setData('currDetails.' + f, a.value);
            vm.setData('ui.dirty', true);
            page.calc(f.indexOf('TOT_') === 0 ? 'TOT_' : '', f);
        },
        dg: function (k) { return page.num(vm.getData('currDetails.' + k)); },
        ds: function (k, v) { vm.setData('currDetails.' + k, v); },
        // 당사 지분율 → 타사 지분율 = 100 − 당사 · 차수·총차 재계산
        onSkatRt: function () {
            page.ds('OTHCO_SKAT_RT', 100 - page.dg('OCO_SKAT_RT'));
            page.calc('', 'OCO_SKAT_RT');
            page.calc('TOT_', 'OCO_SKAT_RT');
        },
        // pfx ''(차수) · 'TOT_'(총차) — 공급가 → 부가세(절사 10%) · 전체 변경 → 당사 = 절사(전체 × 지분율) · 합계 · 타사 = 전체 − 당사
        calc: function (pfx, target) {
            var B = page.define.AMT_BASE;
            var rt = page.dg('OCO_SKAT_RT') / 100;
            if (target === pfx + 'SPLPRC_AMT') { page.ds(pfx + 'VAT', Math.trunc(page.dg(pfx + 'SPLPRC_AMT') * 10 / 100)); }
            if (target === pfx + 'OCO_SPLPRC_AMT') { page.ds(pfx + 'OCO_VAT', Math.trunc(page.dg(pfx + 'OCO_SPLPRC_AMT') * 10 / 100)); }
            // 전체 금액(공급가·부가세·면세)이나 지분율이 바뀌면 당사 재계산
            if (target === 'OCO_SKAT_RT' || B.some(function (b) { return pfx + b === target; }) || target === pfx + 'SPLPRC_AMT') {
                B.forEach(function (b) { page.ds(pfx + 'OCO_' + b, Math.floor(page.dg(pfx + b) * rt)); });
            }
            // 합계 · 타사
            page.ds(pfx + 'CONT_AMT', B.reduce(function (s, b) { return s + page.dg(pfx + b); }, 0));
            page.ds(pfx + 'OCO_CONT_AMT', B.reduce(function (s, b) { return s + page.dg(pfx + 'OCO_' + b); }, 0));
            page.ds(pfx + 'OTHCO_CONT_AMT', page.dg(pfx + 'CONT_AMT') - page.dg(pfx + 'OCO_CONT_AMT'));
            B.forEach(function (b) { page.ds(pfx + 'OTHCO_' + b, page.dg(pfx + b) - page.dg(pfx + 'OCO_' + b)); });
        },
        // 주소검색 결과(공통 AddressFinder) → 우편번호·주소1 · 주소2 비움
        onAddrSelect: function (a) {
            if (!a || page.formLocked()) { return; }
            vm.setData('ui.zipBusy', true);
            setTimeout(function () { vm.setData('ui.zipBusy', false); }, 500);
            vm.setData('currDetails.ZPCD', a.zipCd || '');   // 5자리 새우편번호
            vm.setData('currDetails.ADDR1', a.addr || '');
            vm.setData('currDetails.ADDR2', '');
            vm.setData('ui.dirty', true);
        },

        // ---- 저장 ----
        /**
         * 저장 — 폼 검사 → 폼 변경(ui.dirty)이면 SP 저장(WRK_TP U) → 변경계약 그리드 변경이면 그 저장 → 재조회(보던 행 KEY 복원).
         * 변경이 없으면 app.save 가 「변경 없음」 안내(TB-P40).
         * 확인창·성공 안내는 contract.js set_Form1 과 같다(U 는 CNF002 확인 · UPDATE_SUCCESS).
         *
         * @returns {Promise|undefined} 저장 결과
         */
        saveDetails: async function () {
            var form = view.refs.masterForm;
            if (!vm.getData('masterSel') || (form && !form.isValid())) return;
            var formDirty = !!vm.getData('ui.dirty');
            var detailDirty = app.isDirty('detailStore');
            if (!formDirty && !detailDirty) return app.save('/sob/setGrd_Contract26Dtl', 'detailStore');   // 변경 없음 안내
            if (formDirty) {
                if (!await app.confirm(app.msg('SO_SOB_CHC_C_UPD'))) return;   // AS-IS CNF002 「수정하시겠습니까?」
                await app.post('/sob/setFrm_Contract26', Object.assign({}, vm.getData('currDetails'), { WRK_TP: 'U' }), { successMsg: 'UPDATE_SUCCESS' });
                vm.setData('ui.dirty', false);
            }
            if (detailDirty) await app.save('/sob/setGrd_Contract26Dtl', 'detailStore');
            return page.loadMaster();
        }
    },

    /****************************************************************************
     * Template — 화면 구성
     ****************************************************************************/
    template: `
<VBox flex="1">
    <TitleBar search @search="onSearch">
        <Button label="결재" authLevel="2" />
        <Button label="변경계약관리" authLevel="2" />
        <Button label="계약완료" authLevel="2" />
        <Button label="완료취소" authLevel="2" />
        <Button label="계약종료" authLevel="2" />
        <Button label="차수공사계약증가" authLevel="2" />
        <Button label="삭제" authLevel="2" />
    </TitleBar>

    <SearchBar :model="search" cols="3" labelWidth="72px" guard guardMessage="WRN001" @search="onSearch">
        <Field name="CORP_CD"    nameField="CORP_NM" label="법인" finder="corp" required remember />
        <Field name="SCH_SIT_CD" nameField="SCH_SIT_NM" label="현장" finder="soSit" />
    </SearchBar>

    <HBox flex="1">
        <GridPanel flex="35" title="도급계약정보" :store="masterStore" :selected="masterSel" selectFirst keepSelection="KEY" filterable :frozen="4" guard guardMessage="WRN002">
            <Column field="SIT_CD"       header="현장코드"          type="text"     minWidth="70"  align="middle" merge />
            <Column field="SIT_NM"       header="현장명"            type="text"     minWidth="180" align="start" merge flex="1" />
            <Column field="DGR_CONT_SEQ" header="차수"              type="text"     minWidth="50"  align="middle" />
            <Column field="CHG_CONT_SEQ" header="변경"              type="text"     minWidth="50"  align="middle" />
            <Column field="CONT_FIX"     header="계약완료"          type="select"   minWidth="60" align="middle" :options="[{ label: 'Y', value: '1' }, { label: 'N', value: '0' }]"  />
            <Column field="CONT_DT"      header="계약일자"          type="date"     minWidth="100" align="middle" format="ymd" />
            <Column field="SCNST_DT"     header="공사기간\n(시작)"  type="date"     minWidth="100" align="middle" format="ymd" />
            <Column field="CCNST_DT"     header="공사기간\n(종료)"  type="date"     minWidth="100" align="middle" format="ymd" />
            <Column field="CONT_DIV"     header="계약구분"          type="select"   minWidth="100" align="middle" codeGroup="SOZ002"  />
            <Column field="CONT_AMT"     header="계약금액"          type="number"   minWidth="120" align="end" format="#,##0" />
            <Column field="SPLPRC_AMT"   header="공급가액"          type="number"   minWidth="120" align="end" format="#,##0" />
            <Column field="VAT"          header="부가세액"          type="number"   minWidth="120" align="end" format="#,##0" />            
            <Column field="TXFRE_AMT",              header="공급가액(면세)"  type="text" />
            <Column field="CORP_CD",                header="법인코드"        type="text" />
            <Column field="G_CONT_NM",              header="현장명"          type="text" />
            <Column field="CONT_NO",                header="계약번호"        type="text" />
            <Column field="CONT_NM",                header="계약명"          type="text" />
            <Column field="CCNST_EM_DT",            header="준공검사일자"    type="text" />
            <Column field="TXTN_RT",                header="과세비율"        type="text" />
            <Column field="LM_YN",                  header="주간사여부"      type="text" />
            <Column field="OCO_SKAT_RT",            header="당사지분비율"    type="text" />
            <Column field="OCO_CONT_AMT",           header="당사계약금액"    type="text" />
            <Column field="OCO_SPLPRC_AMT",         header="당사공급가액"    type="text" />
            <Column field="OCO_VAT",                header="당사부가세액"    type="text" />
            <Column field="OCO_TXFRE_AMT",          header="당사비과세금액"  type="text" />
            <Column field="OTHCO_SKAT_RT",          header="타사지분비율"    type="text" />
            <Column field="OTHCO_CONT_AMT",         header="타사계약금액"    type="text" />
            <Column field="OTHCO_SPLPRC_AMT",       header="타사공급가액"    type="text" />
            <Column field="OTHCO_VAT",              header="타사부가세액"    type="text" />
            <Column field="OTHCO_TXFRE_AMT",        header="타사비과세금액"  type="text" />
            <Column field="DLY_CMPS_RT",            header="지체보상비율"    type="text" />
            <Column field="PUB_PVT_DIV",            header="공공민가구분"    type="text" />
            <Column field="ZPCD",                   header="우편번호"        type="text" />
            <Column field="ADDR1",                  header="주소1"           type="text" />
            <Column field="ADDR2",                  header="주소2"           type="text" />
            <Column field="MAIN_MNG_MATT",          header="주요관리사항"    type="text" />
            <Column field="BILCLT_TRMS",            header="수금조건"        type="text" />
            <Column field="NEW_OPN_YN",             header="신규개설여부"    type="text" />
            <Column field="DMST_SIT_YN",            header="공동도급여부"    type="text" />
            <Column field="CONT_PRGS_STATS",        header="계약진행상태"    type="text" />
            <Column field="STAMPTX_DT",             header="인지세납부일자"  type="text" />
            <Column field="STAMPTX_AMT",            header="인지세납부금액"  type="text" />
            <Column field="CTP_DIV",                header="공종구분"        type="text" />
            <Column field="SCNT_YN",                header="하도급여부"      type="text" />
            <Column field="TOT_CONT_AMT",           header="전체_계약금액"   type="text"/>
            <Column field="TOT_SPLPRC_AMT",         header="전체_공급가액"   type="text" />
            <Column field="TOT_VAT",                header="전체_부가세액"   type="text" />
            <Column field="TOT_TXFRE_AMT",          header="전체_공급가액(면세)"    type="text" />
            <Column field="TOT_OCO_CONT_AMT",       header="당사_계약금액"          type="text" />
            <Column field="TOT_OCO_SPLPRC_AMT",     header="당사_공급가액"          type="text" />
            <Column field="TOT_OCO_VAT",            header="당사_부가세액"          type="text" />
            <Column field="TOT_OCO_TXFRE_AMT",      header="당사_공급가액(면세)"    type="text" />
            <Column field="TOT_OTHCO_CONT_AMT",     header="타사_계약금액"          type="text" />
            <Column field="TOT_OTHCO_SPLPRC_AMT",   header="타사_공급가액"          type="text" />
            <Column field="TOT_OTHCO_VAT",          header="타사_부가세액"          type="text" />
            <Column field="TOT_OTHCO_TXFRE_AMT",    header="타사_공급가액(면세)"    type="text" />
            <Column field="KEY",                    header="KEY"               type="text" />
            <Column field="KISCON_ID",              header="KISCON_ID"         type="text" />
            <Column field="REG_DT",                 header="등록일자"          type="text" />
            <Column field="ATFL_GRP",               header="첨부파일"          type="text" />
            <Column field="CONT_TP",                header="회계처리유형"      type="text" />
            <Column field="TOT_AFCHG_SCNST_DT",     header="총착공일자"        type="text" />
            <Column field="TOT_AFCHG_CCNST_DT",     header="총준공일자"        type="text" />
            <Column field="APRV_NO",                header="전자결재문서번호"  type="text" />
            <Column field="APRV_STATS",             header="결제상태"          type="text" />
            <Column field="FNL_APRV_ID",            header="최종결재자ID"      type="text" />
            <Column field="FNL_APRV_DTM",           header="최종결재일시"      type="text" />
            <Column field="GW_CTL_YN",              header="결재통제여부"      type="text" />
            <!--
            <Column field="TXFRE_AMT"    type="number"  header="labels.SOB_TXFRE_AMT"     minWidth="120" align="end" format="#,##0" />
            <Column field="CORP_CD"      type="text"    header="labels.CORP_CD" hidden />
            <Column field="G_CONT_NM"    type="text"    header="labels.SIT_NM" hidden />
            <Column field="CONT_NO"      type="text"    header="labels.CONT_NO" hidden />
            <Column field="CONT_NM"      type="text"    header="labels.CONT_NM" hidden />
            <Column field="KEY"          type="text"    header="KEY" hidden />
            <Column field="ATFL_GRP"     type="text"    header="labels.ATFL" hidden />
            <Column field="APRV_NO"      type="text"    header="labels.APRV_NO" hidden />
            <Column field="APRV_STATS"   type="text"    header="labels.APRV_STATS" hidden />
            <Column field="GW_CTL_YN"    type="select"  header="labels.SOB_CONT_GW_CTL_YN" hidden :options="[{ label: 'Y', value: '1' }, { label: 'N', value: '0' }]"/>
            -->
        </GridPanel>
        <Splitter />
        <VBox flex="45" overflow="hidden">
            <Tabs :value="activeTab" flex="1" overflow="hidden">
                <TabList>
                    <Tab :value="0">{{ "계약정보" }}</Tab>
                    <Tab :value="1">{{ "변경계약내역" }}</Tab>
                    <Tab :value="2">{{ "공동도급사" }}</Tab>
                    <Tab :value="3">{{ "발주처/원도급사" }}</Tab>
                    <Tab :value="4">{{ "보증증권" }}</Tab>
                    <Tab :value="5">{{ "채권정보" }}</Tab>
                    <Tab :value="6">{{ "첨부파일" }}</Tab>
                </TabList>
                <TabPanels flex="1" overflow="hidden">
                    <TabPanel :value="0">
                            <VBox flex="1" overflow="auto">
                                <FormPanel title="상세내용" ref="masterForm" :model="currDetails" columns="3" labelWidth="100px" :disabled="formLocked()">
                                    <Tools>
                                        <Button :label="labels.CHK"      authLevel="2" :disabled="!masterSel" @click="onChkDtl" />
                                        <Button :label="labels.SAVE_DTL" authLevel="2" :disabled="!masterSel" @click="onSaveDtl" />
                                    </Tools>
                                    <Field name="CONT_NM" label="계약명" colspan="3" required compound>
                                        <InputText :value="CONT_NO" width="70px" align="center" disabled />
                                        <InputText :value="DGR_CONT_SEQ" width="70px" align="center" disabled />
                                        <InputText :value="CHG_CONT_SEQ" width="70px" align="center" disabled />
                                        <InputText :value="CONT_NM" :maxLength="100" flex="1" @update:value="onDtlPlain({ name: 'CONT_NM', value: $event })" />
                                    </Field>
                                    <Field name="SIT_CD" label="현장명" colspan="3" compound>
                                        <InputText :value="SIT_CD" align="center" disabled />
                                        <InputText :value="SIT_NM" flex="1" disabled />
                                    </Field>
                                    <Field name="CONT_DT" label="계약일자" required @change="onDtlPlain">
                                        <DatePicker dateFormat="yyyy-mm-dd" valueFormat="yyyyMMdd" />
                                    </Field>
                                    <Field name="CONT_DIV" label="계약구분" required @change="onDtlPlain">
                                        <Select codeGroup="SOZ002" />
                                    </Field>
                                    <Field name="CONT_PRGS_STATS" label="계약진행상태" disabled>
                                        <Select :value="CONT_PRGS_STATS"codeGroup="SOC001" firstRow="E"  />
                                    </Field>
                                    <Field name="SCNST_DT" label="착공(시작)일자" required @change="onDtlPlain">
                                        <DatePicker dateFormat="yyyy-mm-dd" valueFormat="yyyyMMdd" />
                                    </Field>
                                    <Field name="CCNST_DT" label="준공(종료)일자" required @change="onDtlPlain">
                                        <DatePicker dateFormat="yyyy-mm-dd" valueFormat="yyyyMMdd" />
                                    </Field>
                                    <Field name="CCNST_EM_DT" :label="준공검사일자" @change="onDtlPlain">
                                        <DatePicker dateFormat="yyyy-mm-dd" valueFormat="yyyyMMdd" />
                                    </Field>
                                    <Field name="DMST_SIT_YN" label="공동도급여부" required @change="onDtlPlain">
                                        <Select codeGroup="CMN_YN10" firstRow="L" />
                                    </Field>
                                    <Field name="LM_YN" label="주간사여부" required @change="onDtlPlain">
                                        <Select codeGroup="CMN_YN10" firstRow="L" />
                                    </Field>
                                    <Field name="CONT_TP" label="회계처리유형" required @change="onDtlPlain">
                                        <Select codeGroup="SOC006" firstRow="L"/>
                                    </Field>
                                    <Field name="OCO_SKAT_RT" label="당사지분" @change="onDtlPlain">
                                        <InputNumber min="0" max="100" :minFractionDigits="2" :maxFractionDigits="2" />
                                    </Field>
                                    <Field name="OTHCO_SKAT_RT" label="타사지분" @change="onDtlPlain">
                                        <InputNumber min="0" max="100" :minFractionDigits="2" :maxFractionDigits="2" />
                                    </Field>
                                    <Field name="TXTN_RT" label="과세비율" @change="onDtlPlain">
                                        <InputNumber min="0" max="100" :minFractionDigits="2" :maxFractionDigits="2" />
                                    </Field>
                                    <Field name="CTP_DIV" label="공종구분" disabled>
                                        <Select :value="CTP_DIV" codeGroup="SOZ020" firstRow="L" width="110px" />
                                    </Field>
                                    <Field name="PUB_PVT_DIV" label="공공민간구분" @change="onDtlPlain">
                                        <Select codeGroup="SOZ007" firstRow="L" width="110px" />
                                    </Field>
                                    <Field name="DLY_CMPS_RT" label="지체보상비율" @change="onDtlPlain">
                                        <InputNumber min="0" max="9.9999" :minFractionDigits="4" :maxFractionDigits="4" />
                                    </Field>
                                    <Field name="STAMPTX_DT" label="인지세" colspan="2" compound>
                                        <DatePicker :value="STAMPTX_DT" dateFormat="yyyy-mm-dd" valueFormat="yyyyMMdd" @update:value="onDtlPlain({ name: 'STAMPTX_DT', value: $event })" />
                                        <InputNumber :value="STAMPTX_AMT" :aria-label="labels.SOB_CONT_STAMPTX_AMT" :maxFractionDigits="0" @update:value="onDtlPlain({ name: 'STAMPTX_AMT', value: $event })" />
                                    </Field>
                                    <Field name="KISCON_ID" label="KISCON_ID" @change="onDtlPlain">
                                        <InputText :maxLength="30" />
                                    </Field>
                                    <Field name="TOT_AFCHG_SCNST_DT" label="총착공일자" @change="onDtlPlain">
                                        <DatePicker dateFormat="yyyy-mm-dd" valueFormat="yyyyMMdd" />
                                    </Field>
                                    <Field name="TOT_AFCHG_CCNST_DT" label="총준공일자" @change="onDtlPlain">
                                        <DatePicker dateFormat="yyyy-mm-dd" valueFormat="yyyyMMdd" />
                                    </Field>
                                    <Field name="REG_DT" label="등록일자" @change="onDtlPlain">
                                        <DatePicker dateFormat="yyyy-mm-dd" valueFormat="yyyyMMdd" />
                                    </Field>
                                    <Field name="ZPCD" label="주소" colspan="3" compound>
                                        <InputText :value="ZPCD" :maxLength="7" width="90px" @update:value="onDtlPlain({ name: 'ZPCD', value: $event })" />
                                        <AddressFinder label="" :disabled="formLocked()" @select="onAddrSelect" />
                                        <InputText :value="ADDR1" disabled flex="1" />
                                        <InputText :value="ADDR2" :maxLength="100" flex="1" @update:value="onDtlPlain({ name: 'ADDR2', value: $event })" />
                                    </Field>
                                    <Field name="BILCLT_TRMS" label="수금조건" colspan="3" @change="onDtlPlain">
                                        <InputText :maxLength="50" />
                                    </Field>
                                    <Field name="MAIN_MNG_MATT" label="주요관리사항" colspan="3" @change="onDtlPlain">
                                        <Textarea rows="2" />
                                    </Field>
                                </FormPanel>
                                <FormPanel :model="currDetails" title="(차수)계약" columns="4" labelWidth="110px" :disabled="formLocked()">
                                    <Field name="CONT_AMT"         :label="구분" readonly><InputNumber :value="CONT_AMT" /></Field>
                                    <Field name="SPLPRC_AMT"       :label="labels.EXA_SPLPRC_AMT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="VAT"              :label="labels.SOB_VAT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="TXFRE_AMT"        :label="labels.SOB_TXFRE_AMT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="OCO_CONT_AMT"     :label="labels.SOB_OCO_CONT_AMT" readonly><InputNumber :value="OCO_CONT_AMT" /></Field>
                                    <Field name="OCO_SPLPRC_AMT"   :label="labels.SOB_OCO_SPLPRC_AMT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="OCO_VAT"          :label="labels.SOB_OCO_VAT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="OCO_TXFRE_AMT"    :label="labels.SOB_OCO_TXFRE_AMT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="OTHCO_CONT_AMT"   :label="labels.SOB_OTHCO_CONT_AMT" readonly><InputNumber :value="OTHCO_CONT_AMT" /></Field>
                                    <Field name="OTHCO_SPLPRC_AMT" :label="labels.SOB_OTHCO_SPLPRC_AMT" readonly><InputNumber :value="OTHCO_SPLPRC_AMT" /></Field>
                                    <Field name="OTHCO_VAT"        :label="labels.SOB_OTHCO_VAT" readonly><InputNumber :value="OTHCO_VAT" /></Field>
                                    <Field name="OTHCO_TXFRE_AMT"  :label="labels.SOB_OTHCO_TXFRE_AMT" readonly><InputNumber :value="OTHCO_TXFRE_AMT" /></Field>
                                </FormPanel>
                                <FormPanel :model="currDetails" :title="labels.SOB_CONT_T_TOT" columns="4" labelWidth="110px" :disabled="totLocked()">
                                    <Field name="TOT_CONT_AMT"         :label="labels.MM_CONT_AMT" readonly><InputNumber :value="TOT_CONT_AMT" /></Field>
                                    <Field name="TOT_SPLPRC_AMT"       :label="labels.EXA_SPLPRC_AMT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="TOT_VAT"              :label="labels.SOB_VAT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="TOT_TXFRE_AMT"        :label="labels.SOB_TXFRE_AMT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="TOT_OCO_CONT_AMT"     :label="labels.SOB_OCO_CONT_AMT" readonly><InputNumber :value="TOT_OCO_CONT_AMT" /></Field>
                                    <Field name="TOT_OCO_SPLPRC_AMT"   :label="labels.SOB_OCO_SPLPRC_AMT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="TOT_OCO_VAT"          :label="labels.SOB_OCO_VAT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="TOT_OCO_TXFRE_AMT"    :label="labels.SOB_OCO_TXFRE_AMT" @change="onDtlChange"><InputNumber /></Field>
                                    <Field name="TOT_OTHCO_CONT_AMT"   :label="labels.SOB_OTHCO_CONT_AMT" readonly><InputNumber :value="TOT_OTHCO_CONT_AMT" /></Field>
                                    <Field name="TOT_OTHCO_SPLPRC_AMT" :label="labels.SOB_OTHCO_SPLPRC_AMT" readonly><InputNumber :value="TOT_OTHCO_SPLPRC_AMT" /></Field>
                                    <Field name="TOT_OTHCO_VAT"        :label="labels.SOB_OTHCO_VAT" readonly><InputNumber :value="TOT_OTHCO_VAT" /></Field>
                                    <Field name="TOT_OTHCO_TXFRE_AMT"  :label="labels.SOB_OTHCO_TXFRE_AMT" readonly><InputNumber :value="TOT_OTHCO_TXFRE_AMT" /></Field>
                                </FormPanel>                                
                            </VBox>

                    </TabPanel>
                    <!-- 변경계약내역 -->
                    <TabPanel :value="1">

                    </TabPanel>
                    <!-- 공동도급사 -->
                    <TabPanel :value="2">

                    </TabPanel>
                    <!-- 발주처/원도급사 -->
                    <TabPanel :value="3">

                    </TabPanel>
                    <!-- 보증증권 -->
                    <TabPanel :value="4">

                    </TabPanel>
                    <!-- 채권정보 -->
                    <TabPanel :value="5">

                    </TabPanel>
                    <!-- 첨부파일 -->
                    <TabPanel :value="6">

                    </TabPanel>                    
                </TabPanels>
            </Tabs>
        </VBox>
    </HBox>
</VBox>
`
})
