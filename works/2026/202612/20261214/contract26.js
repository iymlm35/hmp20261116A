/**
 * contract26 — contract26(유형 GRID2_FORM 마스터 그리드 + 상세 폼 + 디테일 그리드 · 마스터 선택 → 폼 표시 · 디테일 조회 · 두 그리드 저장)
 * 틀: erp docs/dev-guide/templates/pages/zz-sample-grid2Form.js · 생성 마법사 2026-12-11 · 마스터 TSOC_CONTRACT(계약정보) · 디테일 TSOC_CHG_CONTRACT(변경계약정보 · SIT_CD · DGR_CONT_SEQ → SIT_CD · DGR_CONT_SEQ)
 * 서버: /sob/getGrd_Contract26 · /sob/setGrd_Contract26 · /sob/getGrd_Contract26Dtl · /sob/setGrd_Contract26Dtl
 * 저장 순서: 마스터 변경이 있으면 마스터 → 디테일 변경이 있으면 디테일 → 재조회(디테일 추가는 저장된 마스터에서만)
 *
 * @see 작업기준서 docs/work/so/00-작업기준서.md
 */
({
    /****************************************************************************
     * pageProps — 화면 속성(title · searchOnLoad 등 · 미저장 확인은 정책 CONFIG unsaved.confirm)
     ****************************************************************************/
    title: labels.CONTRACT26_TITLE,
    searchOnLoad: false,

    /****************************************************************************
     * Define — require · define(쓰지 않으면 비워 둠)
     ****************************************************************************/

    /****************************************************************************
     * ViewModel — 조회 조건 · Store · 화면 데이터
     ****************************************************************************/
    viewModel: {
        search: {
            CONT_NM: '',                             // TSOC_CONTRACT.CONT_NM 계약명
            CORP_CD: '',                             // TSOC_CONTRACT.CORP_CD 법인코드
            CONT_DIV: '',                            // TSOC_CONTRACT.CONT_DIV 계약구분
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
            ],
            defaults: { CONT_AMT: 0, SPLPRC_AMT: 0, VAT: 0, TXFRE_AMT: 0, TXTN_RT: 0, LM_YN: 'Y', DMST_SIT_YN: 'Y', SCNT_YN: 'Y', NEW_OPN_YN: 'Y', FNL_DGR_YN: 'Y' },
            data: []
        },
        masterSel: null,                   // 선택 행 = 폼 모델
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
        // 마스터 행이 바뀌면 디테일 조회(폼은 :model 로 따라감) · 신규 마스터는 디테일 없음
        masterSel: function (row) {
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
         * 저장 — 폼 검사 → 마스터 변경 저장 → 디테일 변경 저장 → 재조회(각 그리드 Column required 는 app.save 가 검사).
         *
         * @returns {Promise|undefined} 저장 결과
         */
        onSave: function () {
            var form = view.refs.masterForm;
            if (vm.masterSel && form && !form.isValid()) return;
            var detailDirty = app.isDirty('detailStore');   // 변경 없음 안내는 app.save 가 처리(TB-P40)
            var step = !detailDirty || app.isDirty('masterStore') ? app.save('/sob/setGrd_Contract26', 'masterStore') : Promise.resolve();
            return step.then(function () {
                if (detailDirty) return app.save('/sob/setGrd_Contract26Dtl', 'detailStore');
            }).then(function () {
                return page.loadMaster();
            });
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
        }
    },

    /****************************************************************************
     * Template — 화면 구성
     ****************************************************************************/
    template: `
<VBox flex="1">
    <TitleBar search save @search="onSearch" @save="onSave" />

    <SearchBar :model="search" cols="3" labelWidth="72px" guard="masterStore,detailStore" @search="onSearch">
        <Field name="CORP_CD"    nameField="CORP_NM" label="법인" finder="corp" required remember />
        <Field name="SCH_SIT_CD" nameField="SCH_SIT_NM" label="현장" finder="soSit" />
    </SearchBar>

    <HBox flex="1">
        <GridPanel flex="35" title="도급계약정보" :store="masterStore" :selected="masterSel" selectFirst keepSelection="SIT_CD" filterable :frozen="4">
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
        <VBox flex="40" overflow="hidden">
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
                        <FormPanel ref="masterForm" :title="labels.CONTRACT26_DTL_INFO" :model="masterSel" columns="2" labelWidth="110px" flex="none" :disabled="!masterSel">
                            <Field name="SIT_CD" :label="labels.CONTRACT26_SIT_CD" required maxLength="10" :readonly="!isMasterNew" />
                            <Field name="DGR_CONT_SEQ" :label="labels.CONTRACT26_DGR_CONT_SEQ" required maxLength="3" :readonly="!isMasterNew" />
                            <Field name="CORP_CD" :label="labels.CONTRACT26_CORP_CD" required maxLength="6" />
                            <Field name="CONT_NM" :label="labels.CONTRACT26_CONT_NM" type="textarea" colspan="2" maxLength="300" />
                            <Field name="SIT_NM" :label="labels.CONTRACT26_SIT_NM" type="textarea" colspan="2" maxLength="300" />
                            <Field name="CONT_DIV" :label="labels.CONTRACT26_CONT_DIV" maxLength="10" />
                            <Field name="CTP_DIV" :label="labels.CONTRACT26_CTP_DIV" maxLength="10" />
                            <Field name="CONT_DT" :label="labels.CONTRACT26_CONT_DT" type="date" />
                            <Field name="SCNST_DT" :label="labels.CONTRACT26_SCNST_DT" type="date" />
                            <Field name="CCNST_DT" :label="labels.CONTRACT26_CCNST_DT" type="date" />
                            <Field name="CCNST_EM_DT" :label="labels.CONTRACT26_CCNST_EM_DT" type="date" />
                            <Field name="CONT_AMT" :label="labels.CONTRACT26_CONT_AMT" type="number" />
                            <Field name="SPLPRC_AMT" :label="labels.CONTRACT26_SPLPRC_AMT" type="number" />
                            <Field name="VAT" :label="labels.CONTRACT26_VAT" type="number" />
                            <Field name="TXFRE_AMT" :label="labels.CONTRACT26_TXFRE_AMT" type="number" />
                            <Field name="TXTN_RT" :label="labels.CONTRACT26_TXTN_RT" type="number" />
                            <Field name="LM_YN" :label="labels.CONTRACT26_LM_YN" type="check" />
                            <Field name="OCO_SKAT_RT" :label="labels.CONTRACT26_OCO_SKAT_RT" type="number" />
                            <Field name="OCO_CONT_AMT" :label="labels.CONTRACT26_OCO_CONT_AMT" type="number" />
                            <Field name="OCO_SPLPRC_AMT" :label="labels.CONTRACT26_OCO_SPLPRC_AMT" type="number" />
                            <Field name="OCO_VAT" :label="labels.CONTRACT26_OCO_VAT" type="number" />
                            <Field name="OCO_TXFRE_AMT" :label="labels.CONTRACT26_OCO_TXFRE_AMT" type="number" />
                            <Field name="OTHCO_SKAT_RT" :label="labels.CONTRACT26_OTHCO_SKAT_RT" type="number" />
                            <Field name="OTHCO_CONT_AMT" :label="labels.CONTRACT26_OTHCO_CONT_AMT" type="number" />
                            <Field name="OTHCO_SPLPRC_AMT" :label="labels.CONTRACT26_OTHCO_SPLPRC_AMT" type="number" />
                            <Field name="OTHCO_VAT" :label="labels.CONTRACT26_OTHCO_VAT" type="number" />
                            <Field name="OTHCO_TXFRE_AMT" :label="labels.CONTRACT26_OTHCO_TXFRE_AMT" type="number" />
                            <Field name="DLY_CMPS_RT" :label="labels.CONTRACT26_DLY_CMPS_RT" type="number" />
                            <Field name="PUB_PVT_DIV" :label="labels.CONTRACT26_PUB_PVT_DIV" maxLength="1" />
                            <Field name="DMST_SIT_YN" :label="labels.CONTRACT26_DMST_SIT_YN" type="check" />
                            <Field name="SCNT_YN" :label="labels.CONTRACT26_SCNT_YN" type="check" />
                            <Field name="ZPCD" :label="labels.CONTRACT26_ZPCD" maxLength="7" />
                            <Field name="ADDR1" :label="labels.CONTRACT26_ADDR1" type="textarea" colspan="2" maxLength="300" />
                            <Field name="ADDR2" :label="labels.CONTRACT26_ADDR2" type="textarea" colspan="2" maxLength="300" />
                            <Field name="MAIN_MNG_MATT" :label="labels.CONTRACT26_MAIN_MNG_MATT" type="textarea" colspan="2" maxLength="2000" />
                            <Field name="BILCLT_TRMS" :label="labels.CONTRACT26_BILCLT_TRMS" type="textarea" colspan="2" maxLength="300" />
                            <Field name="NEW_OPN_YN" :label="labels.CONTRACT26_NEW_OPN_YN" type="check" />
                            <Field name="FNL_DGR_YN" :label="labels.CONTRACT26_FNL_DGR_YN" type="check" />
                            <Field name="CONT_PRGS_STATS" :label="labels.CONTRACT26_CONT_PRGS_STATS" maxLength="10" />
                            <Field name="CONT_FIX" :label="labels.CONTRACT26_CONT_FIX" maxLength="1" />
                            <Field name="STAMPTX_DT" :label="labels.CONTRACT26_STAMPTX_DT" type="date" />
                            <Field name="STAMPTX_AMT" :label="labels.CONTRACT26_STAMPTX_AMT" type="number" />
                            <Field name="ATFL_GRP" :label="labels.CONTRACT26_ATFL_GRP" maxLength="50" />
                            <Field name="KISCON_ID" :label="labels.CONTRACT26_KISCON_ID" maxLength="30" />
                            <Field name="REG_DT" :label="labels.CONTRACT26_REG_DT" type="date" />
                            <Field name="CONT_TP" :label="labels.CONTRACT26_CONT_TP" maxLength="10" />
                            <Field name="APRV_NO" :label="labels.CONTRACT26_APRV_NO" maxLength="20" />
                            <Field name="CSH_CONV_CD" :label="labels.CONTRACT26_CSH_CONV_CD" maxLength="20" />
                        </FormPanel>
                        <GridPanel :title="labels.CONTRACT26_DTL" :store="detailStore" :selected="detailSel"
                                   editable add :addDisabled="!masterSel || isMasterNew" delete>
                            <Column field="CHG_CONT_SEQ" :header="labels.CONTRACT26_CHG_CONT_SEQ" width="90" align="center" editOnInsert required maxLength="3" />
                            <Column field="CORP_CD" :header="labels.CONTRACT26_CORP_CD" width="90" align="center" editable required maxLength="6" />
                            <Column field="CHG_CONT_DT" :header="labels.CONTRACT26_CHG_CONT_DT" type="date" width="110" editable />
                            <Column field="BFCHG_CCNST_DT" :header="labels.CONTRACT26_BFCHG_CCNST_DT" type="date" width="110" editable />
                            <Column field="AFCHG_CCNST_DT" :header="labels.CONTRACT26_AFCHG_CCNST_DT" type="date" width="110" editable />
                            <Column field="AFCHG_SKAT_RT" :header="labels.CONTRACT26_AFCHG_SKAT_RT" type="number" format="#,##0.00" width="120" editable summary="sum" />
                            <Column field="AFCHG_TXTN_RT" :header="labels.CONTRACT26_AFCHG_TXTN_RT" type="number" format="#,##0.00" width="120" editable summary="sum" />
                            <Column field="BFCHG_CONT_AMT" :header="labels.CONTRACT26_BFCHG_CONT_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="BFCHG_SPLPRC_AMT" :header="labels.CONTRACT26_BFCHG_SPLPRC_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="BFCHG_VAT" :header="labels.CONTRACT26_BFCHG_VAT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="BFCHG_TXFRE_AMT" :header="labels.CONTRACT26_BFCHG_TXFRE_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="BFCHG_BILCLT_TRMS" :header="labels.CONTRACT26_BFCHG_BILCLT_TRMS" minWidth="150" flex="1" editable maxLength="300" />
                            <Column field="CHG_CONT_AMT" :header="labels.CONTRACT26_CHG_CONT_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="CHG_SPLPRC_AMT" :header="labels.CONTRACT26_CHG_SPLPRC_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="CHG_VAT" :header="labels.CONTRACT26_CHG_VAT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="CHG_TXFRE_AMT" :header="labels.CONTRACT26_CHG_TXFRE_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="AFCHG_BILCLT_TRMS" :header="labels.CONTRACT26_AFCHG_BILCLT_TRMS" minWidth="150" flex="1" editable maxLength="300" />
                            <Column field="OCO_BFCHG_CONT_AMT" :header="labels.CONTRACT26_OCO_BFCHG_CONT_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="OCO_BFCHG_SPLPRC_AMT" :header="labels.CONTRACT26_OCO_BFCHG_SPLPRC_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="OCO_BFCHG_VAT" :header="labels.CONTRACT26_OCO_BFCHG_VAT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="OCO_BFCHG_TXFRE_AMT" :header="labels.CONTRACT26_OCO_BFCHG_TXFRE_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="OCO_CHG_CONT_AMT" :header="labels.CONTRACT26_OCO_CHG_CONT_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="OCO_CHG_SPLPRC_AMT" :header="labels.CONTRACT26_OCO_CHG_SPLPRC_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="OCO_CHG_VAT" :header="labels.CONTRACT26_OCO_CHG_VAT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="OCO_CHG_TXFRE_AMT" :header="labels.CONTRACT26_OCO_CHG_TXFRE_AMT" type="number" format="#,##0" width="120" editable summary="sum" />
                            <Column field="CHG_CONT_PRGS_STATS" :header="labels.CONTRACT26_CHG_CONT_PRGS_STATS" width="110" align="center" editable maxLength="20" />
                            <Column field="FNL_CHG_DGR_YN" :header="labels.CONTRACT26_FNL_CHG_DGR_YN" type="check" width="70" editable />
                            <Column field="CONT_FIX" :header="labels.CONTRACT26_CONT_FIX" width="90" align="center" editable maxLength="1" />
                            <Column field="RMKS" :header="labels.CONTRACT26_RMKS" minWidth="150" flex="1" editable maxLength="1000" />
                            <Column field="BFCHG_SCNST_DT" :header="labels.CONTRACT26_BFCHG_SCNST_DT" type="date" width="110" editable />
                            <Column field="AFCHG_SCNST_DT" :header="labels.CONTRACT26_AFCHG_SCNST_DT" type="date" width="110" editable />
                            <Column field="APRV_NO" :header="labels.CONTRACT26_APRV_NO" width="110" align="center" editable maxLength="20" />
                            <Column field="SIT_CD" hidden />
                            <Column field="DGR_CONT_SEQ" hidden />
                        </GridPanel>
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
