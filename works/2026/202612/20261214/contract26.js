/**
 * contract26 — contract26(유형 GRID2_FORM 마스터 그리드 + 상세 폼 + 디테일 그리드 · 마스터 선택 → 폼 표시 · 디테일 조회 · 두 그리드 저장)
 * 틀: erp docs/dev-guide/templates/pages/zz-sample-grid2Form.js · 생성 마법사 2026-12-11 · 마스터 TSOC_CONTRACT(계약정보) · 디테일 TSOC_CHG_CONTRACT(변경계약정보 · SIT_CD · DGR_CONT_SEQ → SIT_CD · DGR_CONT_SEQ)
 * 저장 순서: 폼 변경이 있으면 폼(SP) → 디테일 변경이 있으면 디테일 → 재조회(디테일 추가는 저장된 마스터에서만)
 *
 */
({
    /****************************************************************************
     * pageProps
     ****************************************************************************/
    title: labels.CONTRACT26_TITLE,
    dirtyCheck: true,   // GridPanel·SearchBar guard(WRN002 · WRN001)가 hasPendingChanges 를 부른다
    unsavedConfirm: 'WRN001',   // 조건 변경 시 미저장 확인 문구(AS-IS WRN001 · SearchBar guardMessage 와 같은 문구)
    searchOnLoad: false,

    /****************************************************************************
     * Define
     ****************************************************************************/
    define: {
        FORM_FIELDS: [
              'CORP_CD', 'SIT_CD', 'SIT_NM', 'DGR_CONT_SEQ', 'CHG_CONT_SEQ'
            , 'CONT_NO', 'CONT_NM', 'CONT_DIV', 'CONT_DT', 'CONT_PRGS_STATS'
            , 'SCNST_DT', 'CCNST_DT', 'CCNST_EM_DT', 'DMST_SIT_YN', 'LM_YN'
            , 'CONT_TP', 'OCO_SKAT_RT', 'OTHCO_SKAT_RT', 'TXTN_RT', 'CTP_DIV'
            , 'PUB_PVT_DIV', 'DLY_CMPS_RT', 'SCNT_YN', 'STAMPTX_DT', 'STAMPTX_AMT'
            , 'KISCON_ID', 'TOT_AFCHG_SCNST_DT', 'TOT_AFCHG_CCNST_DT', 'REG_DT', 'ZPCD'
            , 'ADDR1', 'ADDR2', 'BILCLT_TRMS', 'MAIN_MNG_MATT', 'NEW_OPN_YN'
            , 'CSH_CONV_CD', 'KEY', 'CONT_AMT', 'SPLPRC_AMT', 'VAT'
            , 'TXFRE_AMT', 'OCO_CONT_AMT', 'OCO_SPLPRC_AMT', 'OCO_VAT', 'OCO_TXFRE_AMT'
            , 'OTHCO_CONT_AMT', 'OTHCO_SPLPRC_AMT', 'OTHCO_VAT', 'OTHCO_TXFRE_AMT', 'TOT_CONT_AMT'
            , 'TOT_SPLPRC_AMT', 'TOT_VAT', 'TOT_TXFRE_AMT', 'TOT_OCO_CONT_AMT'
            , 'TOT_OCO_SPLPRC_AMT', 'TOT_OCO_VAT', 'TOT_OCO_TXFRE_AMT','TOT_OTHCO_CONT_AMT', 'TOT_OTHCO_SPLPRC_AMT', 'TOT_OTHCO_VAT', 'TOT_OTHCO_TXFRE_AMT'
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
            CORP_NM: '',                             // 법인명
            SCH_SIT_CD: '',                          // 현장코드
            SCH_SIT_NM: '',                          // 현장명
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
        // ready: 조회조건 초기값(진입 파라미터)을 다 넣었다 · dirty: 폼(currDetails)을 고쳤다(AS-IS frmDtl changed) · newMode: [추가]로 연 신규 폼 · dlgSite: 현장선택 팝업
        ui: { ready: false, dirty: false, newMode: false, dlgSite: false },
        siteSearch: { srchSteNm: '' },     // 현장선택 팝업 조회조건(AS-IS frmDialogRibbon SRCH_STE_NM)
        // 현장선택 팝업 목록(AS-IS ibSheet7 · SP PSOC_DEPT_Q 결과 칸)
        siteStore: {
            fields: [
                'CHK',            // 선택
                'CRDCO_CD',       // 현장코드
                'CRDCO_NM'        // 현장명
            ],
            data: []
        },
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
        , activeTab : 0,
        attach: { uploadId: '', orig: '' },   // 첨부파일 탭 — 현재 첨부 그룹 · 읽어 온 값(바뀌었으면 [저장] 가능)

        // 변경계약내역(읽기 전용) — 서버 한 줄을 transContractHistItems 가 변경전·변경후·증감 3줄로 펴서 싣는다(SP PSOC_CHG_CONT_TAB_Q)
        chgStore: {
            fields: [
                'CHG_CONT_SEQ',                             // 변경차수
                'CHG_CONT_DT',                              // 변경계약일자
                'GUBUN',                                    // 구분(변경전 · 변경후 · 증감)
                'GA_SCNST_DT',                               // (차수)전체 착공일자
                'GA_CCNST_DT',                               // (차수)전체 준공일자
                { name: 'GA_CONT_AMT', type: 'number' },     // (차수)전체 계약금액
                { name: 'GA_SPLPRC_AMT', type: 'number' },   // (차수)전체 공급가액
                { name: 'GA_VAT', type: 'number' },          // (차수)전체 부가세액
                { name: 'GA_TXFRE_AMT', type: 'number' },    // (차수)전체 공급가액(면세)
                { name: 'GO_CONT_AMT', type: 'number' },    // (차수)당사 계약금액
                { name: 'GO_SPLPRC_AMT', type: 'number' },  // (차수)당사 공급가액
                { name: 'GO_VAT', type: 'number' },         // (차수)당사 부가세액
                { name: 'GO_TXFRE_AMT', type: 'number' },   // (차수)당사 공급가액(면세)
                { name: 'GT_CONT_AMT', type: 'number' },    // (차수)타사 계약금액
                { name: 'GT_SPLPRC_AMT', type: 'number' },  // (차수)타사 공급가액
                { name: 'GT_VAT', type: 'number' },         // (차수)타사 부가세액
                { name: 'GT_TXFRE_AMT', type: 'number' },   // (차수)타사 공급가액(면세)
                'TA_SCNST_DT',                               // (총차)전체 착공일자
                'TA_CCNST_DT',                               // (총차)전체 준공일자
                { name: 'TA_CONT_AMT', type: 'number' },     // (총차)전체 계약금액
                { name: 'TA_SPLPRC_AMT', type: 'number' },   // (총차)전체 공급가액
                { name: 'TA_VAT', type: 'number' },          // (총차)전체 부가세액
                { name: 'TA_TXFRE_AMT', type: 'number' },    // (총차)전체 공급가액(면세)
                { name: 'TO_CONT_AMT', type: 'number' },    // (총차)당사 계약금액
                { name: 'TO_SPLPRC_AMT', type: 'number' },  // (총차)당사 공급가액
                { name: 'TO_VAT', type: 'number' },         // (총차)당사 부가세액
                { name: 'TO_TXFRE_AMT', type: 'number' },   // (총차)당사 공급가액(면세)
                { name: 'TT_CONT_AMT', type: 'number' },    // (총차)타사 계약금액
                { name: 'TT_SPLPRC_AMT', type: 'number' },  // (총차)타사 공급가액
                { name: 'TT_VAT', type: 'number' },         // (총차)타사 부가세액
                { name: 'TT_TXFRE_AMT', type: 'number' }    // (총차)타사 공급가액(면세)
            ],
            data: []
        },
        // 공동도급사 — SP PSOC_JOINT_INFO_Q 별칭(사업자번호 = BRNO · 공동도급사코드 = CUST_CD)
        jointStore: {
            fields: [
                'SIT_CD',                                   // 현장코드
                'DGR_CONT_SEQ',                             // 차수계약순번
                'CUST_CD',                                  // 공동도급사코드
                'BRNO',                                     // 사업자번호
                'CUST_NM',                                  // 공동도급사명
                'LM_YN',                                    // 주간사여부
                'UNTK_TP',                                  // 도급유형
                { name: 'SKAT_RT', type: 'number' },        // 지분비율
                { name: 'UNTK_AMT', type: 'number' },       // 도급금액
                { name: 'SPLPRC_AMT', type: 'number' },     // 공급가액
                { name: 'VAT', type: 'number' },            // 부가세액
                { name: 'TXFRE_AMT', type: 'number' },      // 공급가액(면세)
                'CHR_PSN_CADDR',                            // 담당자연락처
                'RMKS'                                      // 비고
            ],
            data: []
        },
        // 발주처/원도급사 — SP PSOC_CUST_INFO_Q 별칭(사업자번호 = BR_NO · 거래처코드 = CUST_CD)
        custStore: {
            fields: [
                'SIT_CD',                                   // 현장코드
                'DGR_CONT_SEQ',                             // 차수계약순번
                'CUST_CD',                                  // 거래처코드(발주처)
                'BR_NO',                                    // 사업자번호
                'CUST_NM',                                  // 업체명
                'ORD_DMD_DIV',                              // 구분
                'CHR_PSN_CADDR',                            // 담당자연락처
                { name: 'SKAT_RT', type: 'number' },        // 지분비율
                'EVAL_REQ_OBJ_YN',                          // 기성청구대상여부
                'REPR_CO_YN'                                // 대표발주처여부(저장 SP 인자 · 화면에 안 보이고 그대로 되돌려 보냄)
            ],
            data: []
        },
        // 보증증권 — SP PSOC_GNT_SCRTS_Q 별칭(발급회사 = CUST_CD)
        gntStore: {
            fields: [
                'SIT_CD',                                   // 현장코드
                'DGR_CONT_SEQ',                             // 차수계약순번
                'SN',                                       // 순번
                'GNT_KND',                                  // 보증종류
                'ISS_ORG',                                  // 발급기관
                'CUST_CD',                                  // 발급회사
                'BR_NO',                                    // 사업자번호
                'CUST_NM',                                  // 거래처명
                'ISS_DT',                                   // 발급일자
                'GNT_STR_DT',                               // 보증시작일자
                'GNT_END_DT',                               // 보증종료일자
                { name: 'CONT_AMT', type: 'number' },       // 계약금액
                { name: 'GNT_RT', type: 'number' },         // 보증비율
                { name: 'GNT_AMT', type: 'number' },        // 보증금액
                'WRR_NO',                                   // 보증서번호
                'GNT_RMKS',                                 // 보증내용
                { name: 'CHRGE', type: 'number' },          // 수수료(보험료)
                'CONT_FR_DT',                               // 계약시작일
                'CONT_TO_DT',                               // 계약종료일
                { name: 'AINT', type: 'number' },           // 약정이자
                { name: 'PREPAY_AMT', type: 'number' },     // 선급금액
                'END_DT',                                   // 소멸일
                'WI_INFO',                                  // 공종
                { name: 'WI_CONT_AMT', type: 'number' },    // 공종별계약금액
                'PDI_DT',                                   // 준공검사일
                'ELEC_QT',                                  // 전력량
                'USE_PLS',                                  // 사용장소
                'CREDITOR_NM',                              // 채권자
                { name: 'USE_AMT', type: 'number' },        // 사용금액
                'EQP_NM',                                   // 장비명
                'SCNST_NM',                                 // 하도급공사명
                'SCUST_NM'                                  // 하도급업체명
            ],
            data: []
        },
        // 채권정보 — SP PSOC_BND_INFO_Q 별칭(발급회사 = CUST_CD · 저장 때 서버가 ISS_CO_CD 로 복사)
        bndStore: {
            fields: [
                'SIT_CD',                                   // 현장코드
                'DGR_CONT_SEQ',                             // 차수계약순번
                'SN',                                       // 순번
                'BND_DIV',                                  // 채권구분
                'BND_NO',                                   // 채권번호
                'DMD_ORG',                                  // 징구기관
                'USAGE',                                    // 용도
                'PUBC_DT',                                  // 발행일자
                'CUST_CD',                                  // 발급회사코드
                'BR_NO',                                    // 사업자번호
                'CUST_NM',                                  // 거래처명
                'SALE_DT',                                  // 매입일자
                'SALE_AMT',                                 // 매출금액
                'DC_AMT',                                   // 할인금액
                { name: 'BUY_AMT', type: 'number' },        // 매입금액
                'BURDEN_AMT',                               // 본인부담액
                'ETM_DT',                                   // 만기일자
                'RECEIPT_AMT',                              // 수납금액
                'SELL_AMT',                                 // 매도금액
                { name: 'CHRGE', type: 'number' },          // 수수료
                'RATE',                                     // 발생이자율
                'PINT',                                     // 선이자
                'STX',                                      // 소득세
                'CTX',                                      // 법인세
                'JTX',                                      // 주민세
                'NTX',                                      // 농특세
                'SBT_PAMT',                                 // 차감지급액
                'SLP_NO'                                    // 전표번호
            ],
            data: []
        }
    },

    /****************************************************************************
     * Watch & Computed — 값 변화 감시(쓰지 않으면 비워 둠)
     ****************************************************************************/
    watch: {
        masterSel: function (currItem) {
            vm.setData('ui.newMode', false);
            page.fillDetails(currItem);
            page.resetTabs(currItem);
            if (!currItem || app.isEmpty(currItem.SIT_CD) || currItem.rowStatus === 'C') { vm.detailStore.clear(); return; }
        },
        // 탭 이동 — 폼(ui.dirty)이나 떠나는 탭의 그리드·첨부를 고쳤으면 확인(WRN002) · 확인하면 폼 변경을 버리고 · 이동한 탭을 조회한다(contract.js activeTab watch). hasChange 는 폼 한정 그대로 두고 탭 변경은 tabDirty 로 따로 본다
        activeTab: async function (to, from) {
            if (vm.getData('ui.tabBack')) { vm.setData('ui.tabBack', false); return; }
            const row = vm.getData('masterSel');
            if (!row || to === from) { return; }
            if (page.hasChange() || page.tabDirty(from)) {
                if (!await app.confirm(app.msg('WRN002'))) {
                    vm.setData('ui.tabBack', true);
                    vm.setData('activeTab', from);
                    return;
                }
                if (page.hasChange()) { page.fillDetails(row); }
            }
            page.fnSearchSelTab(to);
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
         * 진입 파라미터(변경계약관리 등에서 CORP_CD · CORP_NM · SIT_CD · SIT_NM 을 넘겨 열기 · AS-IS jsp 초기값 세팅) → 조회조건 · 법인과 법인명이 있으면 바로 조회.
         * 값 세팅은 silentSet(조건 변경 이벤트 없음) · 파라미터가 없으면 remember 복원값을 덮지 않는다.
         *
         * @returns {Promise|undefined} 자동 조회 결과
         */
        onLoad: function () {
            const p = app.getParams() || {};
            const s = vm.get('search');
            const ok = function (v) { return !app.isEmpty(v) && v !== 'undefined'; };
            if (ok(p.CORP_CD)) { app.silentSet(s, 'CORP_CD', p.CORP_CD); }
            if (ok(p.CORP_NM)) { app.silentSet(s, 'CORP_NM', p.CORP_NM); }
            if (ok(p.SIT_CD)) { app.silentSet(s, 'SCH_SIT_CD', p.SIT_CD); }
            if (ok(p.SIT_NM)) { app.silentSet(s, 'SCH_SIT_NM', p.SIT_NM); }
            vm.setData('ui.ready', true);
            if (ok(p.CORP_CD) && ok(p.CORP_NM)) { return page.loadMaster(); }   // AS-IS onRenderFirstFinish → vpAction.search()
        },
        /**
         * 조회조건 변경 — 선택·폼·탭을 비운다(AS-IS frmRibbon change · 목록 비움은 SearchBar clearOnChange) · 법인이 바뀌면 현장도 비운다.
         * 미저장 확인은 SearchBar guard 가 먼저 묻고, 확인한 뒤에만 이 핸들러가 불린다.
         *
         * @param {Object} c { field, value, old }
         */
        onSearchFieldChange: function (c) {
            if (!c || !vm.getData('ui.ready')) { return; }
            page.resetAll();
            if (c.field === 'CORP_CD' && c.old) {
                const s = vm.get('search');
                app.silentSet(s, 'SCH_SIT_CD', '');
                app.silentSet(s, 'SCH_SIT_NM', '');
            }
        },
        /**
         * 상세내용 [추가] — AS-IS vpAction.addTab1.
         */
        onChkDtl: function () {
            return page.addTab1();
        },
        /**
         * 현장선택 팝업 — 조회 · 확인 · 닫기 · 한 건만 체크.
         */
        onSiteSearch: function () { return page.getTargetSiteItem(); },
        onSiteOk: function () { return page.okSiteSel(); },
        onSiteClose: function () { page.closeSiteSel(); },
        onSiteCellClick: function (e) {
            if (!e || e.field !== 'CHK') { return; }
            const store = vm.getStore('siteStore');
            (store.getData() || []).forEach(function (r) {
                if (r !== e.row && String(r.CHK) === '1') { store.update(r, { CHK: '0' }); }
            });
        },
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
        // 탭 그리드 툴바 save — 성공하면 그 탭만 다시 읽는다(행마다 SIT_CD · DGR_CONT_SEQ 가 실려야 서버 Guard 통과 · 요청 본문은 GridSaveRequest { inserted · updated · deleted })
        onSaveJoint: function (ch) { return page.saveJoint(ch); },
        onSaveCust: function () { return app.save('/sob/setGrd_Contract26Cust', 'custStore', { beforeReload: page.getCust }); },
        onSaveGnt: function () { return app.save('/sob/setGrd_Contract26GntScrts', 'gntStore', { beforeReload: page.getGnt }); },
        onSaveBnd: function () { return app.save('/sob/setGrd_Contract26BndInfo', 'bndStore', { beforeReload: page.getBnd }); },
        // 탭 그리드 툴바 add — 새 행에 현장·차수
        onAddTabRow: function (e) { return page.initNewRow(e); },
    },

    /****************************************************************************
     * Methods — 화면 안 공용 함수(쓰지 않으면 비워 둠)
     ****************************************************************************/
    methods: {
        /**
         * 마스터 조회
         *
         * @returns {Promise} 조회 결과
         */
        loadMaster: function () {
            const isNew = vm.getData('ui.newMode');
            vm.setData('ui.newMode', false);
            vm.detailStore.clear();
            return app.post('/sob/getGrd_Contract26', 'search', 'masterStore').then(function (items) {
                if (isNew) { page.fillDetails(vm.getData('masterSel')); page.resetTabs(); }
                return items;
            });
        },
        /**
         * 디테일 조회.
         *
         * @param {*} currItem 마스터 선택항목(SIT_CD · DGR_CONT_SEQ)
         * @returns {Promise} 조회 결과
         */
        loadDetail: function (currItem) {
            return app.post('/sob/getGrd_Contract26Dtl', { SIT_CD: currItem.SIT_CD, DGR_CONT_SEQ: currItem.DGR_CONT_SEQ }, 'detailStore');
        },

        // ---- 폼(currDetails) — contract.js 의 dtl 과 같은 구조 ----
        num: function (v) {
            const n = parseFloat(String(v == null ? '' : v).replace(/,/g, ''));
            return isNaN(n) ? 0 : n;
        },
        // 결재 통제 — 1010 상신 · 1030 진행 · 3010 완료
        rowLocked: function () {
            const r = vm.getData('masterSel');
            return !!r && (r.APRV_STATS === '1010' || r.APRV_STATS === '1030' || r.APRV_STATS === '3010');
        },
        // 신규 폼([추가] 모드)에서는 선택 행이 있어도 행 대상 버튼을 쓰지 않는다(AS-IS 와 달리 이전 행을 지우는 사고 방지)
        hasRow: function () { const r = vm.getData('masterSel'); return !!r && r.rowStatus !== 'C' && !vm.getData('ui.newMode'); },
        // 폼 편집: 결재 통제가 아니고 계약미완료
        canEditRow: function () {
            const r = vm.getData('masterSel');
            return page.hasRow() && !page.rowLocked() && String(r.CONT_FIX) === '0';
        },
        formLocked: function () { const r = vm.getData('masterSel'); return !(!!vm.getData('ui.newMode') || (!!r && r.rowStatus === 'C') || page.canEditRow()); },
        // 일반공사(CONT_DIV=10)는 총차 칸 잠금(AS-IS $("input[name^='TOT']") readonly)
        totLocked: function () { return page.formLocked() || vm.getData('currDetails.CONT_DIV') === '10'; },
        blankDetails: function () {
            const d = {};
            page.define.FORM_FIELDS.forEach(function (f) { d[f] = ''; });
            return d;
        },
        // 선택 행에서 폼 칸 이름과 같은 값만 복사, gfnCopySheet2Form 대응
        fillDetails: function (row) {
            const d = page.blankDetails();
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
            const f = page.fieldName(a);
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
            const f = page.fieldName(a);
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
            const B = page.define.AMT_BASE;
            const rt = page.dg('OCO_SKAT_RT') / 100;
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

        // 조회조건이 바뀌면 선택·폼·탭을 비운다 — 선택 해제는 silentSet(GridPanel guard 가 한 번 더 묻지 않게) 이라 watch 가 안 불리므로 폼·탭도 직접 비운다
        resetAll: function () {
            vm.setData('ui.newMode', false);
            app.silentSet(vm.dataMap, 'masterSel', null);
            page.fillDetails(null);
            page.resetTabs();
            vm.detailStore.clear();
        },
        // AS-IS vpAction.addTab1 — 폼 편집 열기 · 비움 · WRK_TP I · 법인=조회조건 법인 · 계약구분 10 · 진행상태 1010 · 당사지분 100 · 과세비율 100 (타사지분율은 AS-IS 도 넣지 않는다)
        addTab1: function () {
            const d = page.blankDetails();
            d.CORP_CD = vm.getData('search.CORP_CD');
            d.CONT_DIV = '10';
            d.CONT_PRGS_STATS = '1010';
            d.OCO_SKAT_RT = 100;
            d.TXTN_RT = 100;
            vm.setData('ui.newMode', true);
            vm.setData('currDetails', d);
            vm.setData('ui.dirty', false);
            page.resetTabs();
            vm.detailStore.clear();
        },
        // 계약정보 탭에서 저장직전 현장코드 선택 팝업열기
        openPopTargetSites: function () {
            vm.setData('siteSearch.srchSteNm', '');
            vm.getStore('siteStore').clear();
            vm.setData('ui.dlgSite', true);
            return page.getTargetSiteItem();
        },
        //  법인별 계약정보에 현장정보 입수
        getTargetSiteItem: function () {
            return app.post('/sob/getGrd_Contract26SiteSel', {
                SRCH_CORP_CD: vm.getData('search.CORP_CD'),
                SRCH_STE_NM: vm.getData('siteSearch.srchSteNm')
            }).then(function (resData) {
                const resItems = app.rowsOf(resData);
                if (resItems.length === 1) { resItems[0].CHK = '1'; }
                vm.getStore('siteStore').setData(resItems);
            });
        },
        // AS-IS dialog-SiteSel [확인] — 체크한 현장을 폼에 넣고 신규 저장(저장이 성공해야 팝업이 닫힌다)
        okSiteSel: function () {
            const rows = (vm.getStore('siteStore').getData() || []).filter(function (r) { return String(r.CHK) === '1'; });
            if (!rows.length) {   // 현장이 선택 되어있지 않습니다
                app.alert(app.msg('SOB_CONT_NO_SITE_SEL'));
                return;
            }
            vm.setData('currDetails.SIT_CD', rows[0].CRDCO_CD);
            vm.setData('currDetails.SIT_NM', rows[0].CRDCO_NM);
            return page.saveNew();
        },
        // 닫기 — 검색어와 목록을 비운다(AS-IS dialog close) · 저장 전에 고른 현장은 폼에서도 비운다
        closeSiteSel: function () {
            vm.setData('ui.dlgSite', false);
            vm.setData('siteSearch.srchSteNm', '');
            vm.getStore('siteStore').clear();
            if (vm.getData('ui.newMode')) {
                vm.setData('currDetails.SIT_CD', '');
                vm.setData('currDetails.SIT_NM', '');
            }
        },
        // 신규 저장(WRK_TP I) — AS-IS set_Form1 I · 확인 CNF001 · 성공하면 새 행(현장+001+000)을 따라가며 재조회(확인창 없음)
        saveNew: async function () {
            if (!await app.confirm(app.msg('SAVE_CONFIRM'))) return;   // AS-IS CNF001 「저장하시겠습니까?」
            const res = await app.post('/sob/setFrm_Contract26', Object.assign({}, vm.getData('currDetails'), { WRK_TP: 'I' }));
            if (!res || app.isEmpty(res.SIT_CD)) return;   // 실패면 팝업을 닫지 않는다
            vm.setData('ui.dirty', false);
            vm.setData('ui.newMode', false);
            vm.setData('ui.dlgSite', false);
            vm.setData('siteSearch.srchSteNm', '');
            vm.getStore('siteStore').clear();
            return page.reloadMaster(res.SIT_CD + page.pad3(res.DGR_CONT_SEQ || '001') + '000');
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
            const form = view.refs.masterForm;
            const newMode = !!vm.getData('ui.newMode');
            if ((!newMode && !vm.getData('masterSel')) || (form && !form.isValid())) return;
            const d = vm.getData('currDetails');
            // AS-IS saveTab1 — 착공일 > 준공일이면 알림 후 중단(SP 에는 이 검사가 없다)
            if ((newMode || vm.getData('ui.dirty')) && String(d.SCNST_DT) > String(d.CCNST_DT)) {
                app.alert(app.msg('SOB_CONT_PERD_ERR'));
                return;
            }
            // AS-IS saveTab1 — 현장코드가 비어 있는 신규는 공통현장 선택 팝업(SIT_CD 없음 분기)
            if (newMode) return page.openPopTargetSites();
            const formDirty = !!vm.getData('ui.dirty');
            const detailDirty = app.isDirty('detailStore');
            if (!formDirty && !detailDirty) return app.save('/sob/setGrd_Contract26Dtl', 'detailStore');   // 변경 없음 안내
            if (formDirty) {
                if (!await app.confirm(app.msg('SO_SOB_CHC_C_UPD'))) return;   // AS-IS CNF002 「수정하시겠습니까?」
                await app.post('/sob/setFrm_Contract26', Object.assign({}, vm.getData('currDetails'), { WRK_TP: 'U' }), { successMsg: 'UPDATE_SUCCESS' });
                vm.setData('ui.dirty', false);
            }
            if (detailDirty) await app.save('/sob/setGrd_Contract26Dtl', 'detailStore');
            return page.loadMaster();
        },

        // ---- 탭(변경계약내역 · 공동도급사 · 발주처/원도급사 · 보증증권 · 채권정보 · 첨부) · 진행 · 삭제 — contract.js 흐름을 contract26 엔드포인트(요청 키 UPPER_SNAKE)로 ----
        pad3: function (n) { return ('000' + n).slice(-3); },
        // 결재 통제가 아니고 계약완료 — [완료취소]
        canCnc: function () {
            const r = vm.getData('masterSel');
            return page.hasRow() && !page.rowLocked() && String(r.CONT_FIX) !== '0';
        },
        // 선택된 도급계약정보의 주요값(SIT_CD, DGR_CONT_SEQ, CORP_CD)을 추출
        getPkProps: function () {
            const currItem = vm.getData('masterSel');
            if (!currItem || currItem.rowStatus === 'C' || app.isEmpty(currItem.SIT_CD) || vm.getData('ui.newMode')) { return null; }
            return { SIT_CD: currItem.SIT_CD, DGR_CONT_SEQ: currItem.DGR_CONT_SEQ, CORP_CD: currItem.CORP_CD };
        },
        // 마스터 조회 뒤 focusKey(KEY) 행을 다시 선택 — 차수공사계약증가는 새 차수 행으로
        reloadMaster: function (focusKey) {
            return page.loadMaster().then(function (rows) {
                const hit = focusKey ? (rows || []).filter(function (r) { return r.KEY === focusKey; })[0] : null;
                if (hit) { vm.setData('masterSel', hit); }
            });
        },
        // 마스터 행이 바뀌면 탭 데이터를 비우고 활성 탭이 0 이 아니면 그 탭을 다시 읽는다(AS-IS fnResetAllDtl + fnSearchSelTab)
        resetTabs: function () {
            ['chgStore', 'jointStore', 'custStore', 'gntStore', 'bndStore'].forEach(function (n) { vm.getStore(n).clear(); });
            vm.setData('attach', { uploadId: '', orig: '' });
            const t = vm.getData('activeTab');
            if (t !== 0 && page.getPkProps()) { page.fnSearchSelTab(t); }
        },
        // 떠나는 탭의 미저장 변경 — 탭 그리드(2~5)와 첨부(6)
        tabDirty: function (tab) {
            const names = { 2: 'jointStore', 3: 'custStore', 4: 'gntStore', 5: 'bndStore' };
            if (tab === 6) { return (vm.getData('attach.uploadId') || '') !== (vm.getData('attach.orig') || ''); }
            return !!names[tab] && !!app.isDirty(names[tab]);
        },
        // AS-IS fnSearchSelTab — 선택한 탭 조회(0 은 폼이라 읽을 것 없음)
        fnSearchSelTab: function (selTab) {
            switch (selTab) {
                case 1: return page.getContractHistItems();
                case 2: return page.getJoint();
                case 3: return page.getCust();
                case 4: return page.getGnt();
                case 5: return page.getBnd();
                case 6: return page.getAtfl();
            }
        },
        // 변경계약내역 조회
        getContractHistItems: function () {
            const currParams = page.getPkProps();
            if (!currParams) { return; }
            return app.post('/sob/getGrd_Contract26ChgCont', currParams).then(function (data) {
                vm.getStore('chgStore').setData(page.transContractHistItems(app.rowsOf(data)));
            });
        },
        // getContractHistItems의 결과를 재구성
        transContractHistItems: function (currItems) {
            /**
             * SP PSOC_CHG_CONT_TAB_Q의 컬럼대응 용어 정리
             * CONT_AMT   : 계약금액
             * SPLPRC_AMT : 공급가액
             * VAT        : 부가세액
             * GA  : 차수전체
             * GO  : 차수당사
             * GT  : 차수타사
             * TA  : 총차전체
             * TO  : 총차당사
             * TT  : 총차타사
             * CHA : 증감
             * CHG : 변경
             * BF  : BFCHG, 변경전
             * AF  : AFCHG, 변경후
             */            
            const result = [];
            const targetFieldArr = ['CONT_AMT', 'SPLPRC_AMT', 'VAT', 'TXFRE_AMT'];            
            const groups = { GA: '', GO: 'OCO_', GT: 'OTHCO_', TA: 'TOT_', TO: 'TOT_OCO_', TT: 'TOT_OTHCO_' };
            const types = { BF: 'BFCHG', AF: 'CHG', CHA: 'CHA' };
            currItems.forEach(function (currItem) {
                const dictArr = [
                                  { 
                                    TYPE: 'BF'
                                  , GUBUN: labels.SOB_CONT_GB_BF
                                  , SCNST_DT: currItem.BFCHG_SCNST_DT
                                  , CCNST_DT: currItem.BFCHG_CCNST_DT
                                  , TSCNST_DT: currItem.TOT_BFCHG_SCNST_DT
                                  , TCCNST_DT: currItem.TOT_BFCHG_CCNST_DT
                                  }
                                , { 
                                    TYPE: 'AF'
                                  , GUBUN: labels.SOB_CONT_GB_AF
                                  , SCNST_DT: currItem.AFCHG_SCNST_DT
                                  , CCNST_DT: currItem.AFCHG_CCNST_DT
                                  , TSCNST_DT: currItem.TOT_AFCHG_SCNST_DT
                                  , TCCNST_DT: currItem.TOT_AFCHG_CCNST_DT 
                                  }
                                , { 
                                    TYPE: 'CHA'
                                  , GUBUN: labels.SOB_CONT_GB_CHA
                                  , SCNST_DT: ''
                                  , CCNST_DT: ''
                                  , TSCNST_DT: ''
                                  , TCCNST_DT: '' 
                                  }
                                ];
                dictArr.forEach(function (dArrItem) {
                    const newItem = { 
                                      CHG_CONT_SEQ: currItem.CHG_CONT_SEQ
                                    , CHG_CONT_DT: currItem.CHG_CONT_DT
                                    , GUBUN: dArrItem.GUBUN
                                    , GA_SCNST_DT: dArrItem.SCNST_DT
                                    , GA_CCNST_DT: dArrItem.CCNST_DT
                                    , TA_SCNST_DT: dArrItem.TSCNST_DT
                                    , TA_CCNST_DT: dArrItem.TCCNST_DT 
                                    };
                    Object.keys(groups).forEach(function (currGroup) {
                        targetFieldArr.forEach(function (currFld) { 
                            newItem[currGroup + '_' + currFld] = currItem[groups[currGroup] + types[dArrItem.TYPE] + '_' + currFld]; 
                        });
                    });
                    result.push(newItem);
                });
            });
            return result;
        },
        getJoint: function () {
            const k = page.getPkProps();
            if (!k) { return; }
            return app.post('/sob/getGrd_Contract26Joint', k, 'jointStore');
        },
        getCust: function () {
            const k = page.getPkProps();
            if (!k) { return; }
            return app.post('/sob/getGrd_Contract26Cust', k, 'custStore');
        },
        getGnt: function () {
            const k = page.getPkProps();
            if (!k) { return; }
            return app.post('/sob/getGrd_Contract26GntScrts', k, 'gntStore');
        },
        getBnd: function () {
            const k = page.getPkProps();
            if (!k) { return; }
            return app.post('/sob/getGrd_Contract26BndInfo', k, 'bndStore');
        },
        // AS-IS ibSheetN.addRow({init:{SIT_CD, DGR_CONT_SEQ}}) — 새 행에 현장·차수
        initNewRow: function (e) {
            const k = page.getPkProps();
            if (!k) { return false; }
            const row = e && e.row;
            if (!row) { return; }
            row.SIT_CD = k.SIT_CD;
            row.DGR_CONT_SEQ = k.DGR_CONT_SEQ;
        },
        // 공동도급사 저장 — 행 필수 문구(CO_CTRY_GRID_REQUIRED) · 도급금액 = 공급가 + 부가세 + 면세를 보낸 뒤 그 탭만 다시 읽는다
        saveJoint: async function (ch) {
            const live = (ch.inserted || []).concat(ch.updated || []);
            if (!live.length && !(ch.deleted || []).length) { return; }
            const all = vm.getStore('jointStore').getData() || [];
            // AS-IS 칼럼 순서: BRNO Required · CUST_NM RelatedRequired:BRNO(= CUST_CD) · LM_YN · UNTK_TP Required
            const req = [['BRNO', labels.BRNO], ['CUST_CD', labels.SOB_CONT_JOINT_NM], ['LM_YN', labels.LM_YN], ['UNTK_TP', labels.SOB_CONT_UNTK_TP]];
            for (let j = 0; j < live.length; j++) {
                for (let k = 0; k < req.length; k++) {
                    if (!app.isEmpty(live[j][req[k][0]])) { continue; }
                    // ch 의 행은 엔진 복사본이라 참조 비교가 안 된다 — 값이 같은 원본 그리드 행의 순번을 쓴다
                    const n = all.findIndex(function (o) {
                        return Object.keys(live[j]).every(function (p) { return p.charAt(0) === '_' || o[p] === live[j][p] || (app.isEmpty(o[p]) && app.isEmpty(live[j][p])); });
                    }) + 1;
                    app.alert(app.msg('CO_CTRY_GRID_REQUIRED', [n > 0 ? n : j + 1, req[k][1]]));
                    return;
                }
            }
            live.forEach(function (r) { r.UNTK_AMT = page.num(r.SPLPRC_AMT) + page.num(r.VAT) + page.num(r.TXFRE_AMT); });
            await app.post('/sob/setGrd_Contract26Joint', { inserted: ch.inserted || [], updated: ch.updated || [], deleted: ch.deleted || [] });
            return page.getJoint();
        },
        // 공동도급사 셀 편집 — 사업자번호를 직접 고치면 거래처 초기화 · 공급가액 → 부가세 = 절사(공급가 × 0.1)
        onJointCellEdit: function (args) {
            if (!args || args.source !== 'user') { return; }
            const col = args.field || args.col;
            const row = args.row;
            if (!row || !col) { return; }
            const store = vm.getStore('jointStore');
            if (col === 'BRNO') { store.update(row, { CUST_CD: '', CUST_NM: '' }); }
            else if (col === 'SPLPRC_AMT') { store.update(row, { VAT: Math.trunc(page.num(args.value != null ? args.value : row.SPLPRC_AMT) * 10 / 100) }); }
        },
        // 발주처/원도급사 셀 편집 — 사업자번호를 직접 고치면 거래처 초기화
        onCustCellEdit: function (args) {
            if (!args || args.source !== 'user') { return; }
            const col = args.field || args.col;
            const row = args.row;
            if (!row || !col) { return; }
            if (col === 'BR_NO') { vm.getStore('custStore').update(row, { CUST_CD: '', CUST_NM: '' }); }
        },

        // ---- 첨부 — FilePanel 은 올리고 지우는 즉시 처리 · [저장]은 계약 행의 첨부 그룹(ATFL_GRP)만 기록 ----
        getAtfl: function () {
            const k = page.getPkProps();
            if (!k) { return; }
            return app.post('/sob/getFrm_Contract26Atfl', k).then(function (d) {
                const g = (d && d.ATFL_GRP) || '';
                vm.setData('attach', { uploadId: g, orig: g });
            });
        },
        saveAtfl: function () {
            const k = page.getPkProps();
            if (!k) { return; }
            const grp = vm.getData('attach.uploadId') || '';
            if (grp === (vm.getData('attach.orig') || '')) {   // 저장할 내역이 없습니다
                app.toast(app.msg('ALR001'), 'warn');
                return;
            }
            const key = vm.getData('masterSel').KEY;
            return app.post('/sob/setFrm_Contract26Atfl', { SIT_CD: k.SIT_CD, DGR_CONT_SEQ: k.DGR_CONT_SEQ, ATFL_GRP: grp }).then(function () {
                vm.setData('attach.orig', grp);
                return page.reloadMaster(key);
            });
        },

        // ---- 계약 진행(PSOC_CONTRACT_W) — WRK_TP DGR_CONT 차수공사계약증가 · CONT_CMPL 계약완료 · CONT_CNC 완료취소 · CONT_END 계약종료 ----
        // 법인은 서버가 DB 값으로 채운다 · 본문 값은 저장된 선택 행에서(폼의 저장 전 편집값은 보내지 않는다) · 성공 뒤 재조회 · 차수공사계약증가는 새 차수 행(현장+차수+1+000)을 다시 선택
        setProgress: function (div) {
            const r = vm.getData('masterSel');
            if (!r) { return; }
            const key = div === 'DGR_CONT' ? r.SIT_CD + page.pad3(parseInt(r.DGR_CONT_SEQ, 10) + 1) + '000' : r.KEY;
            return app.post('/sob/setFrm_Contract26Prg', {
                WRK_TP: div, SIT_CD: r.SIT_CD, DGR_CONT_SEQ: r.DGR_CONT_SEQ, CONT_DT: r.CONT_DT, CONT_DIV: r.CONT_DIV, SCNT_YN: r.SCNT_YN
            }).then(function () { return page.reloadMaster(key); });
        },
        btnContDgr: async function () {
            if (!await app.confirm(app.msg('SOB_CONT_DGR_CONFIRM'))) { return; }
            return page.setProgress('DGR_CONT');
        },
        btnContCmpl: async function () {
            const row = vm.getData('masterSel');
            if (!row) { return; }
            if (!await app.confirm(app.msg('SOB_CONT_CMPL_CONFIRM', [row.CONT_NM, row.SIT_CD]))) { return; }
            return page.setProgress('CONT_CMPL');
        },
        btnContCnc: async function () {
            const row = vm.getData('masterSel');
            if (!row) { return; }
            if (!await app.confirm(app.msg('SOB_CONT_CNC_CONFIRM', [row.CONT_NM, row.SIT_CD]))) { return; }
            return page.setProgress('CONT_CNC');
        },
        btnContE: async function () {
            const row = vm.getData('masterSel');
            if (!row) { return; }
            if (!await app.confirm(app.msg('SOB_CONT_END_CONFIRM', [row.CONT_NM, row.SIT_CD]))) { return; }
            return page.setProgress('CONT_END');
        },
        // [변경계약관리] — 변경계약 메뉴 탭(AS-IS gfnOpenMenuTab /sob/chgContract)
        btnChgContract: function () {
            const row = vm.getData('masterSel');
            if (!row) { return; }
            app.open('so_chgContract', { pp: { CORP_CD: vm.getData('search.CORP_CD') || '', CORP_NM: vm.getData('search.CORP_NM') || '',
                                               SIT_CD: row.SIT_CD || '', SIT_NM: row.SIT_NM || '' } });
        },
        // [삭제] — 확인 뒤 폼 저장 엔드포인트의 WRK_TP D(서버는 SIT_CD · DGR_CONT_SEQ 만 쓴다) · 재조회
        deleteContract: async function () {
            const row = vm.getData('masterSel');
            if (!row || !page.canEditRow()) { return; }
            if (!await app.confirm(app.msg('SOB_CONT_DEL_CONFIRM', [row.SIT_NM, row.SIT_CD]))) { return; }
            await app.post('/sob/setFrm_Contract26', { WRK_TP: 'D', SIT_CD: row.SIT_CD, DGR_CONT_SEQ: row.DGR_CONT_SEQ }, { successMsg: 'DELETE_COMPLETE' });
            return page.loadMaster();
        }
    },

    /****************************************************************************
     * Template — 화면 구성
     ****************************************************************************/
    template: `
<VBox flex="1">
    <TitleBar search @search="onSearch">
        <Button label="결재" authLevel="2" :disabled="true" />
        <Button label="변경계약관리" authLevel="2" :disabled="!hasRow()" @click="btnChgContract" />
        <Button label="계약완료" authLevel="2" :disabled="!canEditRow()" @click="btnContCmpl" />
        <Button label="완료취소" authLevel="2" :disabled="!canCnc()" @click="btnContCnc" />
        <Button label="계약종료" authLevel="2" :disabled="!hasRow()" @click="btnContE" />
        <Button label="차수공사계약증가" authLevel="2" :disabled="!hasRow()" @click="btnContDgr" />
        <Button label="삭제" authLevel="2" :disabled="!canEditRow()" @click="deleteContract" />
    </TitleBar>

    <SearchBar :model="search" cols="3" labelWidth="72px" clearOnChange :clearTarget="['masterStore', 'detailStore', 'chgStore', 'jointStore', 'custStore', 'gntStore', 'bndStore']" guard guardMessage="WRN001" @search="onSearch" @field-change="onSearchFieldChange">
        <Field name="CORP_CD"    nameField="CORP_NM" label="법인" finder="corp" required remember />
        <Field name="SCH_SIT_CD" nameField="SCH_SIT_NM" label="현장" finder="soSit" :params="{ CORP_CD: CORP_CD }" :disabled="!CORP_CD" />
    </SearchBar>

    <HBox flex="1">
        <GridPanel flex="35" title="도급계약정보" :store="masterStore" :selected="masterSel" selectDebounce selectFirst keepSelection="KEY" filterable :frozen="4" guard guardMessage="WRN002">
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
                                        <Button :label="labels.CHK"      authLevel="2" searchGate="on" @click="onChkDtl" />
                                        <Button :label="labels.SAVE_DTL" authLevel="2" searchGate="on" @click="onSaveDtl" />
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
                        <GridPanel :store="chgStore" :sortable="false" :rowNum="false" flex="1" :editable="false" :rowStatus="false" :frozen="2">
                            <Column field="CHG_CONT_SEQ" type="text" :header="labels.SOB_CONT_CHG_DGR" minWidth="60" align="middle" merge />
                            <Column field="GUBUN" type="text" :header="labels.DIV" width="60" align="middle" />
                            <Column field="GA_SCNST_DT" type="date" :header="labels.SOB_CONT_SCNST_DT2" :headerGroup="labels.SOB_CONT_G_ALL" width="90" align="middle" format="ymd" />
                            <Column field="GA_CCNST_DT" type="date" :header="labels.SOB_CONT_CCNST_DT2" :headerGroup="labels.SOB_CONT_G_ALL" width="90" align="middle" format="ymd" />
                            <Column field="GA_CONT_AMT" type="number" :header="labels.MM_CONT_AMT" :headerGroup="labels.SOB_CONT_G_ALL" width="110" align="end" format="#,##0" />
                            <Column field="GA_SPLPRC_AMT" type="number" :header="labels.EXA_SPLPRC_AMT" :headerGroup="labels.SOB_CONT_G_ALL" width="110" align="end" format="#,##0" />
                            <Column field="GA_VAT" type="number" :header="labels.SOB_VAT" :headerGroup="labels.SOB_CONT_G_ALL" width="110" align="end" format="#,##0" />
                            <Column field="GA_TXFRE_AMT" type="number" :header="labels.SOB_TXFRE_AMT" :headerGroup="labels.SOB_CONT_G_ALL" width="110" align="end" format="#,##0" />
                            <Column field="GO_CONT_AMT" type="number" :header="labels.MM_CONT_AMT" :headerGroup="labels.SOB_CONT_G_OCO" width="110" align="end" format="#,##0" />
                            <Column field="GO_SPLPRC_AMT" type="number" :header="labels.EXA_SPLPRC_AMT" :headerGroup="labels.SOB_CONT_G_OCO" width="110" align="end" format="#,##0" />
                            <Column field="GO_VAT" type="number" :header="labels.SOB_VAT" :headerGroup="labels.SOB_CONT_G_OCO" width="110" align="end" format="#,##0" />
                            <Column field="GO_TXFRE_AMT" type="number" :header="labels.SOB_TXFRE_AMT" :headerGroup="labels.SOB_CONT_G_OCO" width="110" align="end" format="#,##0" />
                            <Column field="GT_CONT_AMT" type="number" :header="labels.MM_CONT_AMT" :headerGroup="labels.SOB_CONT_G_OTH" width="110" align="end" format="#,##0" />
                            <Column field="GT_SPLPRC_AMT" type="number" :header="labels.EXA_SPLPRC_AMT" :headerGroup="labels.SOB_CONT_G_OTH" width="110" align="end" format="#,##0" />
                            <Column field="GT_VAT" type="number" :header="labels.SOB_VAT" :headerGroup="labels.SOB_CONT_G_OTH" width="110" align="end" format="#,##0" />
                            <Column field="GT_TXFRE_AMT" type="number" :header="labels.SOB_TXFRE_AMT" :headerGroup="labels.SOB_CONT_G_OTH" width="110" align="end" format="#,##0" />
                            <Column field="TA_SCNST_DT" type="date" :header="labels.SOB_CONT_SCNST_DT2" :headerGroup="labels.SOB_CONT_T_ALL" width="90" align="middle" format="ymd" />
                            <Column field="TA_CCNST_DT" type="date" :header="labels.SOB_CONT_CCNST_DT2" :headerGroup="labels.SOB_CONT_T_ALL" width="90" align="middle" format="ymd" />
                            <Column field="TA_CONT_AMT" type="number" :header="labels.MM_CONT_AMT" :headerGroup="labels.SOB_CONT_T_ALL" width="110" align="end" format="#,##0" />
                            <Column field="TA_SPLPRC_AMT" type="number" :header="labels.EXA_SPLPRC_AMT" :headerGroup="labels.SOB_CONT_T_ALL" width="110" align="end" format="#,##0" />
                            <Column field="TA_VAT" type="number" :header="labels.SOB_VAT" :headerGroup="labels.SOB_CONT_T_ALL" width="110" align="end" format="#,##0" />
                            <Column field="TA_TXFRE_AMT" type="number" :header="labels.SOB_TXFRE_AMT" :headerGroup="labels.SOB_CONT_T_ALL" width="110" align="end" format="#,##0" />
                            <Column field="TO_CONT_AMT" type="number" :header="labels.MM_CONT_AMT" :headerGroup="labels.SOB_CONT_T_OCO" width="110" align="end" format="#,##0" />
                            <Column field="TO_SPLPRC_AMT" type="number" :header="labels.EXA_SPLPRC_AMT" :headerGroup="labels.SOB_CONT_T_OCO" width="110" align="end" format="#,##0" />
                            <Column field="TO_VAT" type="number" :header="labels.SOB_VAT" :headerGroup="labels.SOB_CONT_T_OCO" width="110" align="end" format="#,##0" />
                            <Column field="TO_TXFRE_AMT" type="number" :header="labels.SOB_TXFRE_AMT" :headerGroup="labels.SOB_CONT_T_OCO" width="110" align="end" format="#,##0" />
                            <Column field="TT_CONT_AMT" type="number" :header="labels.MM_CONT_AMT" :headerGroup="labels.SOB_CONT_T_OTH" width="110" align="end" format="#,##0" />
                            <Column field="TT_SPLPRC_AMT" type="number" :header="labels.EXA_SPLPRC_AMT" :headerGroup="labels.SOB_CONT_T_OTH" width="110" align="end" format="#,##0" />
                            <Column field="TT_VAT" type="number" :header="labels.SOB_VAT" :headerGroup="labels.SOB_CONT_T_OTH" width="110" align="end" format="#,##0" />
                            <Column field="TT_TXFRE_AMT" type="number" :header="labels.SOB_TXFRE_AMT" :headerGroup="labels.SOB_CONT_T_OTH" width="110" align="end" format="#,##0" />
                        </GridPanel>
                    </TabPanel>
                    <!-- 공동도급사 -->
                    <TabPanel :value="2">
                        <GridPanel :store="jointStore" :sortable="false" :frozen="2" flex="1" actionBar="toolbar" :editable="hasRow()" add delete save rowStatus filterable :rowNumHeader="labels.SEQ"
                                   @add="onAddTabRow" @save="onSaveJoint" @cell-edit="onJointCellEdit">
                            <Column field="BRNO" type="finder" :finder="{ type: 'custcode', valueField: 'BR_RR_NO' }" :fillMap="{ CUST_CD: 'CUST_CD', CUST_NM: 'CUST_NM' }"
                                    :header="labels.BRNO" minWidth="110" align="middle" format="bizNo" editOnInsert required />
                            <Column field="CUST_NM" requiredWhen="BRNO" type="text" :header="labels.SOB_CONT_JOINT_NM" minWidth="200" flex="1" align="start" :editable="false" />
                            <Column field="LM_YN" type="select" :options="[{ label: labels.SOB_CONT_LM_Y, value: '1' }, { label: labels.SOB_CONT_LM_N, value: '0' }]" :header="labels.LM_YN" minWidth="90" align="middle" editable required />
                            <Column field="UNTK_TP" type="select" codeGroup="SOZ008" :header="labels.SOB_CONT_UNTK_TP" minWidth="80" align="middle" editable required />
                            <Column field="SKAT_RT" type="number" :header="labels.SOB_CONT_SKAT_RT" minWidth="80" align="end" format="#,##0.00" editable />
                            <Column field="UNTK_AMT" type="number" :header="labels.UNTK_AMT" minWidth="120" align="end" format="#,##0" formula="$SPLPRC_AMT+$VAT+$TXFRE_AMT" :editable="false" />
                            <Column field="SPLPRC_AMT" type="number" :header="labels.EXA_SPLPRC_AMT" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="VAT" type="number" :header="labels.SOB_VAT" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="TXFRE_AMT" type="number" :header="labels.SOB_TXFRE_AMT" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="CHR_PSN_CADDR" type="text" :header="labels.CHARGER_CONTACT" minWidth="110" align="middle" format="phone" editable :maxLength="100" />
                            <Column field="RMKS" type="text" :header="labels.RMKS" minWidth="120" align="start" editable :maxLength="50" />
                            <Column field="SIT_CD" type="text" :header="labels.SIT_CD" hidden />
                            <Column field="DGR_CONT_SEQ" type="text" :header="labels.DGR" hidden />
                            <Column field="CUST_CD" type="text" :header="labels.CUST_CD" hidden />
                        </GridPanel>
                    </TabPanel>
                    <!-- 발주처/원도급사 -->
                    <TabPanel :value="3">
                        <GridPanel :store="custStore" :sortable="false" flex="1" actionBar="toolbar" :editable="hasRow()" add delete save rowStatus filterable :rowNumHeader="labels.SEQ"
                                   @add="onAddTabRow" @save="onSaveCust" @cell-edit="onCustCellEdit">
                            <Column field="ORD_DMD_DIV" type="select" codeGroup="SOC003" :header="labels.DIV" minWidth="80" align="start" editOnInsert required />
                            <Column field="BR_NO" type="finder" :finder="{ type: 'custcode', valueField: 'BR_RR_NO' }" :fillMap="{ CUST_CD: 'CUST_CD', CUST_NM: 'CUST_NM' }"
                                    :header="labels.BRNO" minWidth="110" align="middle" format="bizNo" editOnInsert required />
                            <Column field="CUST_NM" requiredWhen="BR_NO" type="text" :header="labels.PARTNER_NM" minWidth="100" width="200" flex="1" align="start" :editable="false" />
                            <Column field="CHR_PSN_CADDR" type="text" :header="labels.CHARGER_CONTACT" minWidth="110" align="middle" format="phone" editable :maxLength="100" />
                            <Column field="SKAT_RT" type="number" :header="labels.SOB_CONT_SKAT_RT" minWidth="80" align="end" format="#,##0.00" editable />
                            <Column field="EVAL_REQ_OBJ_YN" type="select" :options="[{ label: 'Y', value: '1' }, { label: 'N', value: '0' }]" :header="labels.SOB_CONT_EVAL_REQ_OBJ_YN" minWidth="70" align="middle" editable required />
                            <Column field="SIT_CD" type="text" :header="labels.SIT_CD" hidden />
                            <Column field="DGR_CONT_SEQ" type="text" :header="labels.DGR" hidden />
                            <Column field="CUST_CD" type="text" :header="labels.CUST_CD" hidden />
                            <Column field="REPR_CO_YN" type="text" header="REPR_CO_YN" hidden />
                        </GridPanel>
                    </TabPanel>
                    <!-- 보증증권 -->
                    <TabPanel :value="4">
                        <GridPanel :store="gntStore" :sortable="false" :frozen="1" flex="1" actionBar="toolbar" :editable="hasRow()" add delete save rowStatus filterable :rowNumHeader="labels.SEQ"
                                   @add="onAddTabRow" @save="onSaveGnt">
                            <Column field="GNT_KND" type="select" codeGroup="SOC004" :header="labels.SOB_CONT_GNT_KND" minWidth="160" align="start" editable />
                            <Column field="ISS_ORG" type="text" :header="labels.VNDR_ISS_ORG" minWidth="150" align="start" editable :maxLength="100" />
                            <Column field="ISS_DT" type="date" :header="labels.SOB_CONT_ISS_DT" minWidth="95" align="middle" format="ymd" editable />
                            <Column field="GNT_STR_DT" type="date" :header="labels.SOB_CONT_GNT_STR_DT" minWidth="95" align="middle" format="ymd" editable />
                            <Column field="GNT_END_DT" type="date" :header="labels.SOB_CONT_GNT_END_DT" minWidth="95" align="middle" format="ymd" editable />
                            <Column field="CONT_AMT" type="number" :header="labels.MM_CONT_AMT" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="GNT_RT" type="number" :header="labels.SOB_CONT_GNT_RT" minWidth="80" align="end" format="#,##0.00" editable />
                            <Column field="GNT_AMT" type="number" :header="labels.DMNY_AM" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="WRR_NO" type="text" :header="labels.SOB_CONT_WRR_NO" minWidth="130" align="start" editable :maxLength="30" />
                            <Column field="GNT_RMKS" type="text" :header="labels.GNT_CTS" minWidth="170" align="start" editable :maxLength="300" />
                            <Column field="CHRGE" type="number" :header="labels.SOB_CONT_CHRGE" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="CONT_FR_DT" type="date" :header="labels.CONTRACT_START_DATE" minWidth="95" align="middle" format="ymd" editable />
                            <Column field="CONT_TO_DT" type="date" :header="labels.CONTRACT_END_DATE" minWidth="95" align="middle" format="ymd" editable />
                            <Column field="AINT" type="number" :header="labels.SOB_CONT_AINT" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="PREPAY_AMT" type="number" :header="labels.MMC_OC_PRPD_AMT" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="END_DT" type="date" :header="labels.SOB_CONT_END_DT" minWidth="95" align="middle" format="ymd" editable />
                            <Column field="WI_INFO" type="text" :header="labels.CTP" minWidth="130" align="start" editable :maxLength="100" />
                            <Column field="WI_CONT_AMT" type="number" :header="labels.SOB_CONT_WI_CONT_AMT" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="PDI_DT" type="date" :header="labels.SOB_CONT_PDI_DT" minWidth="100" align="middle" format="ymd" editable />
                            <Column field="ELEC_QT" type="text" :header="labels.SOB_CONT_ELEC_QT" minWidth="80" align="start" editable :maxLength="50" />
                            <Column field="USE_PLS" type="text" :header="labels.SOB_CONT_USE_PLS" minWidth="150" align="start" editable :maxLength="100" />
                            <Column field="CREDITOR_NM" type="text" :header="labels.SOB_CONT_CREDITOR_NM" minWidth="100" align="middle" editable :maxLength="30" />
                            <Column field="USE_AMT" type="number" :header="labels.SOB_CONT_USE_AMT" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="EQP_NM" type="text" :header="labels.EQ_EQMT_NM" minWidth="110" align="start" editable :maxLength="50" />
                            <Column field="SCNST_NM" type="text" :header="labels.SOB_CONT_SCNST_NM" minWidth="130" align="start" editable :maxLength="100" />
                            <Column field="SCUST_NM" type="text" :header="labels.SOB_CONT_SCUST_NM" minWidth="110" align="start" editable :maxLength="100" />
                            <Column field="SIT_CD" type="text" :header="labels.SIT_CD" hidden />
                            <Column field="DGR_CONT_SEQ" type="text" :header="labels.DGR" hidden />
                            <Column field="SN" type="text" :header="labels.SEQ" hidden />
                            <Column field="CUST_CD" type="text" :header="labels.CUST_CD" hidden />
                            <Column field="BR_NO" type="text" :header="labels.BRNO" hidden />
                            <Column field="CUST_NM" type="text" :header="labels.PARTNER_NM" hidden />
                        </GridPanel>
                    </TabPanel>
                    <!-- 채권정보 -->
                    <TabPanel :value="5">
                        <GridPanel :store="bndStore" :sortable="false" :frozen="1" flex="1" actionBar="toolbar" :editable="hasRow()" add delete save rowStatus filterable :rowNumHeader="labels.SEQ"
                                   @add="onAddTabRow" @save="onSaveBnd">
                            <Column field="BND_DIV" type="select" codeGroup="SOC005" :header="labels.SOB_CONT_BND_DIV" minWidth="100" align="start" editable />
                            <Column field="DMD_ORG" type="text" :header="labels.SOB_CONT_DMD_ORG" minWidth="150" align="start" editable :maxLength="100" />
                            <Column field="USAGE" type="text" :header="labels.AIQ_TARGET_PURPOSE" minWidth="180" align="start" editable :maxLength="200" />
                            <Column field="SALE_DT" type="date" :header="labels.SOB_CONT_SALE_DT" minWidth="100" align="middle" format="ymd" editable />
                            <Column field="BUY_AMT" type="number" :header="labels.SOB_CONT_BUY_AMT" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="CHRGE" type="number" :header="labels.SOB_CONT_CHRGE2" minWidth="120" align="end" format="#,##0" editable />
                            <Column field="SIT_CD" type="text" :header="labels.SIT_CD" hidden />
                            <Column field="DGR_CONT_SEQ" type="text" :header="labels.DGR" hidden />
                            <Column field="SN" type="text" :header="labels.SEQ" hidden />
                            <Column field="BND_NO" type="text" :header="labels.SOB_CONT_BND_NO" hidden />
                            <Column field="PUBC_DT" type="text" :header="labels.PUBC_DT" hidden />
                            <Column field="CUST_CD" type="text" :header="labels.CUST_CD" hidden />
                            <Column field="BR_NO" type="text" :header="labels.BRNO" hidden />
                            <Column field="CUST_NM" type="text" :header="labels.PARTNER_NM" hidden />
                            <Column field="SALE_AMT" type="text" :header="labels.SOB_CONT_SALE_AMT" hidden />
                            <Column field="DC_AMT" type="text" :header="labels.SOB_CONT_DC_AMT" hidden />
                            <Column field="BURDEN_AMT" type="text" :header="labels.SOB_CONT_BURDEN_AMT" hidden />
                            <Column field="ETM_DT" type="text" :header="labels.EQ_NOTE_ETM_DT" hidden />
                            <Column field="RECEIPT_AMT" type="text" :header="labels.SOB_CONT_RECEIPT_AMT" hidden />
                            <Column field="SELL_AMT" type="text" :header="labels.SOB_CONT_SELL_AMT" hidden />
                            <Column field="RATE" type="text" :header="labels.SOB_CONT_RATE" hidden />
                            <Column field="PINT" type="text" :header="labels.SOB_CONT_PINT" hidden />
                            <Column field="STX" type="text" :header="labels.SOB_CONT_STX" hidden />
                            <Column field="CTX" type="text" :header="labels.SOB_CONT_CTX" hidden />
                            <Column field="JTX" type="text" :header="labels.SOB_CONT_JTX" hidden />
                            <Column field="NTX" type="text" :header="labels.SOB_CONT_NTX" hidden />
                            <Column field="SBT_PAMT" type="text" :header="labels.SOB_CONT_SBT_PAMT" hidden />
                            <Column field="SLP_NO" type="text" :header="labels.SLP_NO" hidden />
                        </GridPanel>
                    </TabPanel>
                    <!-- 첨부파일 -->
                    <TabPanel :value="6">
                        <VBox flex="1" overflow="auto">
                            <HBox pack="end">
                                <Button :label="labels.SAVE_DTL" :disabled="!hasRow()" @click="saveAtfl" />
                            </HBox>
                            <FilePanel fileGroupId="so_contract" handler="sys" :uploadId="attach.uploadId" :readonly="!hasRow()" flex="1" />
                        </VBox>
                    </TabPanel>                    
                </TabPanels>
            </Tabs>
        </VBox>
    </HBox>

    <!-- 현장선택 팝업(AS-IS dialog-SiteSel · ibSheet7) -->
    <ModalDialog :visible="ui.dlgSite" :title="labels.SIT_CD" width="580px" @hide="onSiteClose">
        <VBox>
            <div>{{ labels.SOB_CONT_DLG_SIT_TIP }}</div>
            <SearchBar :model="siteSearch" cols="1" labelWidth="72px" @search="onSiteSearch">
                <Field name="srchSteNm" :label="labels.SIT_NM">
                    <InputText :value="srchSteNm" width="200px" />
                </Field>
            </SearchBar>
            <GridPanel :store="siteStore" :rowNum="false" :title="labels.SOB_CONT_DLG_SIT_LIST" height="305px" :editable="false" :rowStatus="false" @cell-click="onSiteCellClick">
                <Column field="CHK" type="check" trueValue="1" falseValue="0" :header="labels.SEL" minWidth="50" align="middle" editable noChanged />
                <Column field="CRDCO_CD" type="text" :header="labels.SIT_CD" minWidth="80" align="middle" />
                <Column field="CRDCO_NM" type="text" :header="labels.SIT_NM" minWidth="300" flex="1" align="start" />
            </GridPanel>
        </VBox>
        <HBox pack="center">
            <Button :label="labels.CONFIRM" @click="onSiteOk" />
            <Button :label="labels.CANCEL" severity="danger" @click="onSiteClose" />
        </HBox>
    </ModalDialog>
</VBox>
`
})
