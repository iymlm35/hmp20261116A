package hmplus.erp.so.sob.service;

import hmplus.erp.so.sob.mapper.Contract26Mapper;
import hmplus.erp.common.conv.AuditSupport;
import hmplus.erp.common.support.MapSupport;
import hmplus.erp.sys.base.SpModeSupport;
import hmplus.framework.core.context.AccessContextHolder;
import hmplus.framework.core.context.UserContextHolder;
import hmplus.framework.core.datasource.UseDataSource;
import hmplus.framework.core.dto.AccessContext;
import hmplus.framework.core.dto.GridSaveRequest;
import hmplus.framework.core.exception.BizError;
import hmplus.framework.core.permission.DataScopeIntent;
import hmplus.framework.core.service.ConfigService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Consumer;
import java.util.function.ToIntFunction;

/**
 * contract26(contract26) 기반 서비스 — JAVA 판(Contract26Mapper SQL · mybatis/mapper/erp-sob-contract26.xml).
 *
 */
@Service
@RequiredArgsConstructor
@UseDataSource(systemId = "ERP", datasourceId = "MAIN")
public class Contract26Service {

    private final Contract26Mapper mapper;
    private final Contract26Guard guard;
    private final ConfigService configService;

    // ======== 조회 ========

    /**
     * 목록 조회
     *
     * @param parm 
     * @return 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> list(Map<String, Object> parm) {
        Map<String, Object> arg = new HashMap<>();
        arg.put("WRK_TP", "Q");
        arg.put("CORP_CD", MapSupport.nullIfEmpty(parm, "CORP_CD"));
        arg.put("SIT_CD", MapSupport.nullIfEmpty(parm, "SCH_SIT_CD"));
        arg.put("CHK_FINAL", MapSupport.nullIfEmpty(parm, "CHK_FINAL"));
        arg.put("CHK_ALL", MapSupport.nullIfEmpty(parm, "CHK_ALL"));
        arg.put("CHG_FIX_ONLY", "Y".equalsIgnoreCase(configService.getValue("ERP", "SO", "contract.query.chg-fixed-only", "N").trim()) ? "Y" : "N");
        return SpModeSupport.call(() -> mapper.selectList(arg));
    }

    /**
     * 변경계약 탭 조회
     *
     * @param parm
     * @return 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listChgCont(Map<String, Object> parm) {
        Map<String, Object> arg = keyArg(parm, "Q");
        return SpModeSupport.call(() -> mapper.selectChgCont(arg));
    }

    /**
     * 공동도급사 조회
     *
     * @param parm
     * @return 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listJoint(Map<String, Object> parm) {
        Map<String, Object> arg = keyArg(parm, "Q");
        return SpModeSupport.call(() -> mapper.selectJoint(arg));
    }

    /**
     * 발주처/원도급사 조회
     *
     * @param parm
     * @return 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listCustInfo(Map<String, Object> parm) {
        Map<String, Object> arg = keyArg(parm, "Q1".equals(MapSupport.nullIfEmpty(parm, "WRK_TP")) ? "Q1" : "Q");
        return SpModeSupport.call(() -> mapper.selectCustInfo(arg));
    }

    /**
     * 보증증권 조회
     *
     * @param parm
     * @return 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listGntScrts(Map<String, Object> parm) {
        Map<String, Object> arg = keyArg(parm, "Q");
        return SpModeSupport.call(() -> mapper.selectGntScrts(arg));
    }

    /**
     * 채권정보 조회
     *
     * @param parm
     * @return 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listBndInfo(Map<String, Object> parm) {
        Map<String, Object> arg = keyArg(parm, "Q");
        return SpModeSupport.call(() -> mapper.selectBndInfo(arg));
    }

    /**
     * 현장선택 조회
     *
     * @param parm
     * @return 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listSiteSel(Map<String, Object> parm) {
        Map<String, Object> arg = new HashMap<>();
        arg.put("WRK_TP", "Q");
        String corp = MapSupport.nullIfEmpty(parm, "SRCH_CORP_CD");
        arg.put("CORP_CD", corp != null ? corp : MapSupport.nullIfEmpty(parm, "CORP_CD"));
        arg.put("SIT_NM", MapSupport.nullIfEmpty(parm, "SRCH_STE_NM"));
        SpModeSupport.worker(arg);
        return SpModeSupport.call(() -> mapper.selectSiteSel(arg));
    }

    /**
     * 첨부파일 코드 조회
     *
     * @param parm
     * @return
     */
    @Transactional(readOnly = true)
    public Map<String, Object> getAtflGrp(Map<String, Object> parm) {
        Map<String, Object> row = mapper.selectAtflGrp(corpKeyArg(parm));
        return row == null ? Map.of() : row;
    }

    private Map<String, Object> keyArg(Map<String, Object> parm, String wrkTp) {
        Map<String, Object> arg = new HashMap<>();
        arg.put("WRK_TP", wrkTp);
        arg.put("SIT_CD", MapSupport.nullIfEmpty(parm, "SIT_CD"));
        arg.put("DGR_CONT_SEQ", MapSupport.nullIfEmpty(parm, "DGR_CONT_SEQ"));
        requireCorpScope((String) arg.get("SIT_CD"), (String) arg.get("DGR_CONT_SEQ"));   // 조회도 세션 법인 범위 밖 계약이면 거절
        return SpModeSupport.worker(arg);
    }

    private Map<String, Object> corpKeyArg(Map<String, Object> parm) {
        Map<String, Object> arg = new HashMap<>();
        arg.put("SIT_CD", MapSupport.nullIfEmpty(parm, "SIT_CD"));
        arg.put("DGR_CONT_SEQ", MapSupport.nullIfEmpty(parm, "DGR_CONT_SEQ"));
        arg.put("CORP_CD", requireCorpScope((String) arg.get("SIT_CD"), (String) arg.get("DGR_CONT_SEQ")));
        return arg;
    }

    // ======== 저장 ========

    /**
     * 계약정보 저장
     *
     * @param
     * @return
     */
    @Transactional(rollbackFor = Exception.class)
    public Map<String, Object> saveForm(Map<String, Object> map) {
        Map<String, Object> row = blankToNull(map);
        String tp = String.valueOf(row.get("WRK_TP"));
        if ("D".equals(tp)) {
            return deleteForm(row);
        }
        String wrkTp = "I".equals(tp) ? "I" : "U";
        if ("I".equals(wrkTp) && row.get("NEW_OPN_YN") == null) { 
            row.put("NEW_OPN_YN", row.get("SIT_CD") == null ? "1" : "0");
        }
        row.put("WRK_TP", wrkTp);
        if ("I".equals(wrkTp)) {
            requireNewCorpScope((String) row.get("CORP_CD"));
            row.put("CONT_PRGS_STATS", "1010");
            row.put("SCNT_YN", "0");
        } else {
            row.put("CORP_CD", requireCorpScope((String) row.get("SIT_CD"), (String) row.get("DGR_CONT_SEQ")));
            Map<String, Object> key = new HashMap<>();
            key.put("SIT_CD", row.get("SIT_CD"));
            key.put("DGR_CONT_SEQ", row.get("DGR_CONT_SEQ"));
            Map<String, Object> keep = mapper.selectContKeep(key);
            for (String k : new String[] {"CONT_PRGS_STATS", "CTP_DIV", "SCNT_YN"}) {
                row.put(k, keep == null ? null : keep.get(k));
            }
        }
        SpModeSupport.worker(row);
        AuditSupport.stamp(row);
        SpModeSupport.run(() -> mapper.callContractS(row));
        Map<String, Object> res = new LinkedHashMap<>();
        if ("I".equals(wrkTp)) {
            Object sitCd = row.get("SIT_CD");
            if (sitCd == null) {
                sitCd = mapper.selectNewSitCd(row);
            }
            res.put("SIT_CD", sitCd);
            res.put("DGR_CONT_SEQ", "001");
        } else {
            res.put("SIT_CD", row.get("SIT_CD"));
            res.put("DGR_CONT_SEQ", row.get("DGR_CONT_SEQ"));
        }
        return res;
    }

    /** 계약정보 삭제 */
    private Map<String, Object> deleteForm(Map<String, Object> row) {
        Map<String, Object> arg = new HashMap<>();
        arg.put("WRK_TP", "D");
        arg.put("SIT_CD", row.get("SIT_CD"));
        arg.put("DGR_CONT_SEQ", row.get("DGR_CONT_SEQ"));    
        arg.put("JOINT_ASR_DEL_YN", "N".equalsIgnoreCase(configService.getValue("ERP", "SO", "contract.delete.joint-assurance", "Y").trim()) ? "N" : "Y");
        requireCorpScope((String) arg.get("SIT_CD"), (String) arg.get("DGR_CONT_SEQ"));
        SpModeSupport.worker(arg);
        AuditSupport.stamp(arg);
        SpModeSupport.run(() -> mapper.callContractS(arg));
        Map<String, Object> res = new LinkedHashMap<>();
        res.put("SIT_CD", arg.get("SIT_CD"));
        res.put("DGR_CONT_SEQ", arg.get("DGR_CONT_SEQ"));
        return res;
    }

    /**
     * 공동도급사 저장
     *
     * @param
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveJoint(GridSaveRequest<Map<String, Object>> req) {
        // 도급금액(UNTK_AMT)은 화면 값을 믿지 않고 서버에서 공급가(SPLPRC_AMT) + 부가세(VAT) + 면세(TXFRE_AMT)로 다시 계산
        saveChildren(req, mapper::callJointS, row -> {
            if (!"D".equals(row.get("WRK_TP"))) {
                row.put("UNTK_AMT", MapSupport.numOrZero(row, "SPLPRC_AMT")
                        .add(MapSupport.numOrZero(row, "VAT"))
                        .add(MapSupport.numOrZero(row, "TXFRE_AMT")));
            }
        });
    }

    /**
     * 발주처/원도급사 저장
     *
     * @param
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveCustInfo(GridSaveRequest<Map<String, Object>> req) {
        saveChildren(req, mapper::callCustInfoS, row -> { });
    }

    /**
     * 보증증권 저장
     *
     * @param
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveGntScrts(GridSaveRequest<Map<String, Object>> req) {
        saveChildren(req, mapper::callGntScrtsS, row -> { });
    }

    /**
     * 채권정보 저장
     *
     * @param
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveBndInfo(GridSaveRequest<Map<String, Object>> req) {
        saveChildren(req, mapper::callBndInfoS, row -> {
            if (row.get("ISS_CO_CD") == null && row.get("CUST_CD") != null) {
                row.put("ISS_CO_CD", row.get("CUST_CD"));
            }
        });
    }

    /** 진행상태 변경 WRK_TP 허용값 — 차수공사계약증가 · 계약완료 · 완료취소 · 계약종료(PSOC_CONTRACT_W). */
    private static final Set<String> PRG_WRK_TPS = Set.of("DGR_CONT", "CONT_CMPL", "CONT_CNC", "CONT_END");

    /**
     * 진행상태 변경
     *
     * @param
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveProgress(Map<String, Object> map) {
        Map<String, Object> row = blankToNull(map);
        if (!PRG_WRK_TPS.contains(String.valueOf(row.get("WRK_TP")))) {
            throw new BizError("INVALID_PARAM", "WRK_TP");
        }
        row.put("CORP_CD", requireCorpScope((String) row.get("SIT_CD"), (String) row.get("DGR_CONT_SEQ")));
        SpModeSupport.worker(row);
        AuditSupport.stamp(row);
        SpModeSupport.run(() -> mapper.callContractW(row));
    }

    /**
     * 첨부 그룹 저장
     *
     * @param
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveAtfl(Map<String, Object> map) {
        Map<String, Object> row = blankToNull(map);
        row.put("CORP_CD", requireCorpScope((String) row.get("SIT_CD"), (String) row.get("DGR_CONT_SEQ")));
        AuditSupport.stamp(row);
        mapper.updateAtfl(row);
    }

    /**
     * 탭 그리드 4개(공동도급 · 발주처 · 보증증권 · 채권)가 같이 쓰는 저장
     */
    private void saveChildren(GridSaveRequest<Map<String, Object>> req, ToIntFunction<Map<String, Object>> sp, Consumer<Map<String, Object>> prep) {
        List<Map<String, Object>> items = new ArrayList<>();
        Set<String> checked = new HashSet<>();
        for (Map<String, Object> src : SpModeSupport.rows(req)) {
            Map<String, Object> currItem = blankToNull(src);
            guard.checkChild(currItem);
            if (checked.add(currItem.get("SIT_CD") + "|" + currItem.get("DGR_CONT_SEQ"))) {
                requireCorpScope((String) currItem.get("SIT_CD"), (String) currItem.get("DGR_CONT_SEQ"));
            }
            prep.accept(currItem);
            AuditSupport.stamp(currItem);
            items.add(currItem);
        }
        for (Map<String, Object> currItem : items) {
            SpModeSupport.run(() -> sp.applyAsInt(currItem));
        }
    }

    // ======== 공용 ========

    /**
     * 법인코드에 대한 현장코드, 차수 검사 
     * @param sitCd
     * @param dgrContSeq
     * @return
     */
    private String requireCorpScope(String sitCd, String dgrContSeq) {
        Map<String, Object> arg = new HashMap<>();
        arg.put("SIT_CD", sitCd);
        arg.put("DGR_CONT_SEQ", dgrContSeq);
        String corp = mapper.selectContCorpCd(arg);
        if (corp != null && !isUnrestricted() && !corp.equals(UserContextHolder.getCurrentCompanyId())) {
            throw new BizError("ACCESS_DENIED");
        }
        return corp;
    }

    /** 신규(I) 저장 — 기존 계약이 없어 요청의 법인코드를 직접 검사한다(비었으면 거절 · 법인 제한 사용자는 세션 법인만) */
    private void requireNewCorpScope(String corp) {
        if (corp == null) {
            throw new BizError("INVALID_PARAM", "CORP_CD");
        }
        if (!isUnrestricted() && !corp.equals(UserContextHolder.getCurrentCompanyId())) {
            throw new BizError("ACCESS_DENIED");
        }
    }

    private boolean isUnrestricted() {
        AccessContext ac = AccessContextHolder.getContext();
        return ac != null && ac.getDataScopeIntent() != null && ac.getDataScopeIntent().kind() == DataScopeIntent.Kind.UNRESTRICTED;
    }


    /**
     * Map의 빈 문자열 값을 null로 바꾼 사본을 반환하는 헬퍼
     * @param src
     * @return
     */
    private Map<String, Object> blankToNull(Map<String, Object> src) {
        Map<String, Object> out = new HashMap<>();
        for (Map.Entry<String, Object> e : src.entrySet()) {
            Object v = e.getValue();
            out.put(e.getKey(), v instanceof String str && str.isBlank() ? null : v);
        }
        return out;
    }
}
