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
import hmplus.framework.core.service.cud.CudEngine;
import hmplus.framework.core.service.cud.MapCudPort;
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
 * <p>SP 판은 {@code Contract26SpService}(CONFIG impl.mode.service.hmplus.erp.so.sob.service.Contract26Service=SP)이며
 * 메서드 이름 · 인자 · 반환형이 같다(TB-J27). 부르는 쪽(Controller)은 이 클래스만 주입한다.
 * 저장은 CudEngine.saveMap · 감사 14칸은 AuditSupport.stamp · 빈 문자열은 MapSupport.emptyToNull(틀 ZzSampleService). 화면 유형 GRID2_FORM · 표 TSOC_CONTRACT(계약정보).</p>
 *
 * @see 작업기준서 docs/work/so/00-작업기준서.md
 * @since 2026-12-11
 */
@Service
@RequiredArgsConstructor
@UseDataSource(systemId = "ERP", datasourceId = "MAIN")
public class Contract26Service {

    private final Contract26Mapper mapper;
    private final Contract26Guard guard;
    private final CudEngine cud;
    private final ConfigService configService;

    /**
     * 목록 조회 — SP VPLUS40.PSOC_CONTRACT_Q.
     *
     * @param parm 조회 조건 { CORP_CD · SCH_SIT_CD · CHK_FINAL(1 최종차수만) · CHK_ALL(1 계약종료건 포함) }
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
        // 변경계약 확정 조건 — CONFIG SO/contract.query.chg-fixed-only(N 기본 = 운영 Oracle 조건 없음 · Y = 확정 변경계약만) · ContractService·ContMngServiceImpl 과 같은 값
        arg.put("CHG_FIX_ONLY", "Y".equalsIgnoreCase(configService.getValue("ERP", "SO", "contract.query.chg-fixed-only", "N").trim()) ? "Y" : "N");
        return SpModeSupport.call(() -> mapper.selectList(arg));
    }

    /**
     * 목록 그리드 저장 — 삭제 → 수정 → 추가 순(CudEngine).
     *
     * @param req 변경 행
     */
    @Transactional(rollbackFor = Exception.class)
    public void save(GridSaveRequest<Map<String, Object>> req) {
        saveMain(req);
    }

    /** 계약정보 저장 — 행마다 Guard 검사 뒤 CudEngine 이 insert · update · delete 로 나눔 · 삭제면 디테일 먼저. */
    private void saveMain(GridSaveRequest<Map<String, Object>> req) {
        SpModeSupport.rows(req).forEach(guard::checkMaster);
        cud.saveMap(req, new MapCudPort() {
            @Override
            public void insert(Map<String, Object> row) {
                mapper.insert(stamp(row));
            }

            @Override
            public int update(Map<String, Object> keys, Map<String, Object> values) {
                // 조회 SP 가 돌려주지 않는 칸(FNL_DGR_YN 등)이 null 로 덮이지 않게 현재 행 위에 보낸 값만 얹는다(UPDATE 는 전 칼럼 SET)
                Map<String, Object> cur = mapper.selectOne(keys);
                if (cur == null) {
                    return 0;
                }
                Map<String, Object> q = new HashMap<>(cur);
                q.putAll(values);
                q.putAll(keys);
                return mapper.update(stamp(q));
            }

            @Override
            public int delete(Map<String, Object> keys) {
                mapper.deleteAllDtl(keys);
                return mapper.delete(keys);
            }

            @Override
            public Map<String, Object> find(Map<String, Object> keys) {
                return mapper.selectOne(keys);
            }
        }, spec -> spec.keys("SIT_CD", "DGR_CONT_SEQ"));
    }

    /**
     * 변경계약정보 조회(마스터 키 SIT_CD · DGR_CONT_SEQ).
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ }
     * @return 디테일 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listDtl(Map<String, Object> parm) {
        return mapper.selectListDtl(parm);
    }

    /**
     * 변경계약정보 그리드 저장(CudEngine · 키 "SIT_CD", "DGR_CONT_SEQ", "CHG_CONT_SEQ").
     *
     * @param req 변경 행
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveDtl(GridSaveRequest<Map<String, Object>> req) {
        SpModeSupport.rows(req).forEach(guard::checkDtl);
        cud.saveMap(req, new MapCudPort() {
            @Override
            public void insert(Map<String, Object> row) {
                mapper.insertDtl(stamp(row));
            }

            @Override
            public int update(Map<String, Object> keys, Map<String, Object> values) {
                Map<String, Object> q = new HashMap<>(values);
                q.putAll(keys);
                return mapper.updateDtl(stamp(q));
            }

            @Override
            public int delete(Map<String, Object> keys) {
                return mapper.deleteDtl(keys);
            }

            @Override
            public Map<String, Object> find(Map<String, Object> keys) {
                return null;
            }
        }, spec -> spec.keys("SIT_CD", "DGR_CONT_SEQ", "CHG_CONT_SEQ"));
    }

    /**
     * 계약정보 폼 저장(I · U · D) — 고객 SP VPLUS40.PSOC_CONTRACT_S. 필수 · 결재 잠금 · 계약완료 · 준공 · 삭제 검사는 SP 가 한다(참고 fw-contMng set_ContMng · del_ContMng).
     *
     * @param map 계약 폼 한 건(대문자 칼럼 키) + WRK_TP(I · U · D)
     * @return { SIT_CD · DGR_CONT_SEQ } — 신규 채번이면 방금 넣은 행에서 다시 읽은 값
     */
    @Transactional(rollbackFor = Exception.class)
    public Map<String, Object> saveForm(Map<String, Object> map) {
        Map<String, Object> row = blankToNull(map);
        String tp = String.valueOf(row.get("WRK_TP"));
        if ("D".equals(tp)) {
            return deleteForm(row);
        }
        String wrkTp = "I".equals(tp) ? "I" : "U";
        if ("I".equals(wrkTp) && row.get("NEW_OPN_YN") == null) {   // 신규개설여부가 없으면 현장코드 유무로 정함(없으면 1 채번 · 있으면 0 연결)
            row.put("NEW_OPN_YN", row.get("SIT_CD") == null ? "1" : "0");
        }
        row.put("WRK_TP", wrkTp);
        if ("I".equals(wrkTp)) {
            row.put("CONT_PRGS_STATS", "1010");   // 서버 채움 — 신규 '1010'
            row.put("SCNT_YN", "0");              // 서버 채움 — 신규 '0'
        } else {
            row.put("CORP_CD", requireCorpScope((String) row.get("SIT_CD"), (String) row.get("DGR_CONT_SEQ")));   // 수정은 기존 계약 법인 그대로 · 범위 밖이면 거절
            Map<String, Object> key = new HashMap<>();
            key.put("SIT_CD", row.get("SIT_CD"));
            key.put("DGR_CONT_SEQ", row.get("DGR_CONT_SEQ"));
            Map<String, Object> keep = mapper.selectContKeep(key);
            for (String k : new String[] {"CONT_PRGS_STATS", "CTP_DIV", "SCNT_YN"}) {   // 서버 채움 칸은 DB 현재 값 그대로
                row.put(k, keep == null ? null : keep.get(k));
            }
        }
        SpModeSupport.worker(row);
        AuditSupport.stamp(row);   // 호출 시스템 · 서비스 — SP 인자 CALLER_*
        SpModeSupport.run(() -> mapper.callContractS(row));
        Map<String, Object> res = new LinkedHashMap<>();
        if ("I".equals(wrkTp)) {
            // 신규는 SP 가 차수 '001' 로 넣고 채번(NEW_OPN_YN '1')이면 현장코드를 SP 안에서 만든다 — 방금 넣은 행을 다시 읽어 돌려준다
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

    /** 계약정보 삭제(D) — SIT_CD · DGR_CONT_SEQ · JOINT_ASR_DEL_YN 만 SP 에 넘긴다. */
    private Map<String, Object> deleteForm(Map<String, Object> row) {
        Map<String, Object> arg = new HashMap<>();
        arg.put("WRK_TP", "D");
        arg.put("SIT_CD", row.get("SIT_CD"));
        arg.put("DGR_CONT_SEQ", row.get("DGR_CONT_SEQ"));
        // 연대보증권 삭제 여부 — CONFIG SO/contract.delete.joint-assurance(Y 기본 = 운영 Oracle 동작 · N = 유지) · ContMngServiceImpl.del_ContMng 와 같은 값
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

    // ===== AS-IS Contract.xml 컨버전 추가분(2026-12-14) — 탭 조회 · 탭 그리드 저장 · 진행상태 · 첨부 · 결재 =====

    /** 진행상태 변경 WRK_TP 허용값 — 차수공사계약증가 · 계약완료 · 완료취소 · 계약종료(PSOC_CONTRACT_W). */
    private static final Set<String> PRG_WRK_TPS = Set.of("DGR_CONT", "CONT_CMPL", "CONT_CNC", "CONT_END");

    /**
     * 변경계약 탭 조회 — SP VPLUS40.PSOC_CHG_CONT_TAB_Q.
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ }
     * @return 변경계약 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listChgCont(Map<String, Object> parm) {
        Map<String, Object> arg = keyArg(parm, "Q");
        return SpModeSupport.call(() -> mapper.selectChgCont(arg));
    }

    /**
     * 공동도급사 조회 — SP VPLUS40.PSOC_JOINT_INFO_Q.
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ }
     * @return 공동도급사 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listJoint(Map<String, Object> parm) {
        Map<String, Object> arg = keyArg(parm, "Q");
        return SpModeSupport.call(() -> mapper.selectJoint(arg));
    }

    /**
     * 발주처/원도급사 · 감리/설계 조회 — SP VPLUS40.PSOC_CUST_INFO_Q.
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ · WRK_TP('Q' 발주/원도급(기본) · 'Q1' 감리/설계) }
     * @return 거래처 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listCustInfo(Map<String, Object> parm) {
        Map<String, Object> arg = keyArg(parm, "Q1".equals(MapSupport.nullIfEmpty(parm, "WRK_TP")) ? "Q1" : "Q");
        return SpModeSupport.call(() -> mapper.selectCustInfo(arg));
    }

    /**
     * 보증증권 조회 — SP VPLUS40.PSOC_GNT_SCRTS_Q.
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ }
     * @return 보증증권 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listGntScrts(Map<String, Object> parm) {
        Map<String, Object> arg = keyArg(parm, "Q");
        return SpModeSupport.call(() -> mapper.selectGntScrts(arg));
    }

    /**
     * 채권정보 조회 — SP VPLUS40.PSOC_BND_INFO_Q.
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ }
     * @return 채권정보 목록
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listBndInfo(Map<String, Object> parm) {
        Map<String, Object> arg = keyArg(parm, "Q");
        return SpModeSupport.call(() -> mapper.selectBndInfo(arg));
    }

    /**
     * 현장선택 조회 — SP VPLUS40.PSOC_DEPT_Q. AS-IS 키 SRCH_CORP_CD · SRCH_STE_NM 을 SP 인자 법인 · 현장명 자리에 넣는다(SRCH_CORP_CD 가 없으면 CORP_CD).
     *
     * @param parm { SRCH_CORP_CD · SRCH_STE_NM }
     * @return 현장 목록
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
     * 첨부파일 코드 조회(평 SQL).
     *
     * @param parm { CORP_CD · SIT_CD · DGR_CONT_SEQ }
     * @return { ATFL_GRP } — 없으면 빈 Map
     */
    @Transactional(readOnly = true)
    public Map<String, Object> getAtflGrp(Map<String, Object> parm) {
        Map<String, Object> row = mapper.selectAtflGrp(corpKeyArg(parm));
        return row == null ? Map.of() : row;
    }

    /**
     * 결재정보 조회(한 행).
     *
     * @param parm { CORP_CD · SIT_CD · DGR_CONT_SEQ }
     * @return { APRV_NO · APRV_NO_GW · APRV_STATS } — 없으면 빈 Map
     */
    @Transactional(readOnly = true)
    public Map<String, Object> getAprvInfo(Map<String, Object> parm) {
        Map<String, Object> row = mapper.selectAprvInfo(corpKeyArg(parm));
        return row == null ? Map.of() : row;
    }

    /**
     * 전자결재 본문 조회 — SP VPLUS40.PSOC_CONTRACT_GW_Q(인자 4 · 작업자 인자 없음).
     *
     * @param parm { CORP_CD · SIT_CD · DGR_CONT_SEQ }
     * @return 결과 집합
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> listAprvBody(Map<String, Object> parm) {
        Map<String, Object> arg = corpKeyArg(parm);
        arg.put("WRK_TP", "Q");
        return SpModeSupport.call(() -> mapper.selectAprvBody(arg));
    }

    /**
     * 공동도급사 그리드 저장 — 삭제 → 수정 → 추가 순으로 행마다 SP VPLUS40.PSOC_JOINT_INFO_S(행 키 CUST_CD → @p_COLL_UNTKCO_CD).
     *
     * @param req 변경 행(행마다 SIT_CD · DGR_CONT_SEQ 포함)
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveJoint(GridSaveRequest<Map<String, Object>> req) {
        saveChildren(req, mapper::callJointS, row -> { });
    }

    /**
     * 발주처/원도급사 그리드 저장 — 삭제 → 수정 → 추가 순으로 행마다 SP VPLUS40.PSOC_CUST_INFO_S(행 키 CUST_CD → @p_ORD_DMDPLC_CD · REPR_CO_YN 대표발주처).
     *
     * @param req 변경 행(행마다 SIT_CD · DGR_CONT_SEQ 포함)
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveCustInfo(GridSaveRequest<Map<String, Object>> req) {
        saveChildren(req, mapper::callCustInfoS, row -> { });
    }

    /**
     * 보증증권 그리드 저장 — 삭제 → 수정 → 추가 순으로 행마다 SP VPLUS40.PSOC_GNT_SCRTS_S(행 키 CUST_CD → @p_ISS_CO · 미사용 칸).
     *
     * @param req 변경 행(행마다 SIT_CD · DGR_CONT_SEQ 포함)
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveGntScrts(GridSaveRequest<Map<String, Object>> req) {
        saveChildren(req, mapper::callGntScrtsS, row -> { });
    }

    /**
     * 채권정보 그리드 저장 — 삭제 → 수정 → 추가 순으로 행마다 SP VPLUS40.PSOC_BND_INFO_S.
     * 조회 SP 가 발급회사코드를 CUST_CD 별칭으로 돌려주므로 ISS_CO_CD 가 비어 있고 CUST_CD 가 있으면 복사한다.
     *
     * @param req 변경 행(행마다 SIT_CD · DGR_CONT_SEQ 포함)
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveBndInfo(GridSaveRequest<Map<String, Object>> req) {
        saveChildren(req, mapper::callBndInfoS, row -> {
            if (row.get("ISS_CO_CD") == null && row.get("CUST_CD") != null) {
                row.put("ISS_CO_CD", row.get("CUST_CD"));
            }
        });
    }

    /**
     * 진행상태 변경 — SP VPLUS40.PSOC_CONTRACT_W(WRK_TP DGR_CONT · CONT_CMPL · CONT_CNC · CONT_END). 법인은 서버 값(DB 의 그 계약 법인)으로 덮는다.
     *
     * @param map { WRK_TP · SIT_CD · DGR_CONT_SEQ · CONT_DT · CONT_DIV · SCNT_YN }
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
     * 첨부 그룹 저장(AS-IS set_ContractAtfl · set_ContractAtflF 합침) — 계약 법인 범위 검사 뒤 ATFL_GRP 만 UPDATE.
     *
     * @param map { SIT_CD · DGR_CONT_SEQ · ATFL_GRP }
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveAtfl(Map<String, Object> map) {
        Map<String, Object> row = blankToNull(map);
        row.put("CORP_CD", requireCorpScope((String) row.get("SIT_CD"), (String) row.get("DGR_CONT_SEQ")));
        AuditSupport.stamp(row);
        mapper.updateAtfl(row);
    }

    /**
     * 결재번호 저장(AS-IS set_ContSoAprvInfo) — 결재 상신 뒤 서버 안에서만 부른다(Controller 에 노출하지 않음).
     *
     * @param map { SIT_CD · DGR_CONT_SEQ · APRV_NO }
     */
    @Transactional(rollbackFor = Exception.class)
    public void saveAprvNo(Map<String, Object> map) {
        Map<String, Object> row = blankToNull(map);
        row.put("CORP_CD", requireCorpScope((String) row.get("SIT_CD"), (String) row.get("DGR_CONT_SEQ")));
        AuditSupport.stamp(row);
        mapper.updateAprvNo(row);
    }

    /**
     * 탭 그리드 4개(공동도급 · 발주처 · 보증증권 · 채권)가 같이 쓰는 저장 — 삭제 → 수정 → 추가(SpModeSupport.rows)에 WRK_TP 를 붙여 행마다 SP 호출.
     * 부모 키 SIT_CD · DGR_CONT_SEQ 는 GridSaveRequest 에 마스터 칸이 없어 기존 saveDtl 처럼 행마다 들어 있어야 한다(없으면 Guard 가 거절).
     * 법인 범위 검사는 SP 를 부르기 전에 계약(키)별로 한 번씩 모두 마친다.
     */
    private void saveChildren(GridSaveRequest<Map<String, Object>> req, ToIntFunction<Map<String, Object>> sp, Consumer<Map<String, Object>> prep) {
        List<Map<String, Object>> rows = new ArrayList<>();
        Set<String> checked = new HashSet<>();
        for (Map<String, Object> src : SpModeSupport.rows(req)) {
            Map<String, Object> row = blankToNull(src);
            guard.checkChild(row);
            if (checked.add(row.get("SIT_CD") + "|" + row.get("DGR_CONT_SEQ"))) {
                requireCorpScope((String) row.get("SIT_CD"), (String) row.get("DGR_CONT_SEQ"));
            }
            prep.accept(row);
            AuditSupport.stamp(row);
            rows.add(row);
        }
        for (Map<String, Object> row : rows) {
            SpModeSupport.run(() -> sp.applyAsInt(row));
        }
    }

    /** 조회 SP 인자 — WRK_TP · SIT_CD · DGR_CONT_SEQ + 작업자(SpModeSupport.worker · WRK_USER_GROUP 은 비움). */
    private Map<String, Object> keyArg(Map<String, Object> parm, String wrkTp) {
        Map<String, Object> arg = new HashMap<>();
        arg.put("WRK_TP", wrkTp);
        arg.put("SIT_CD", MapSupport.nullIfEmpty(parm, "SIT_CD"));
        arg.put("DGR_CONT_SEQ", MapSupport.nullIfEmpty(parm, "DGR_CONT_SEQ"));
        requireCorpScope((String) arg.get("SIT_CD"), (String) arg.get("DGR_CONT_SEQ"));   // 조회도 세션 법인 범위 밖 계약이면 거절
        return SpModeSupport.worker(arg);
    }

    /** 첨부 · 결재 조회 인자 — SIT_CD · DGR_CONT_SEQ 로 법인 범위를 검사하고 CORP_CD 는 클라이언트 값 대신 그 계약의 서버 값으로 덮는다(계약이 없으면 null → 결과 없음). */
    private Map<String, Object> corpKeyArg(Map<String, Object> parm) {
        Map<String, Object> arg = new HashMap<>();
        arg.put("SIT_CD", MapSupport.nullIfEmpty(parm, "SIT_CD"));
        arg.put("DGR_CONT_SEQ", MapSupport.nullIfEmpty(parm, "DGR_CONT_SEQ"));
        arg.put("CORP_CD", requireCorpScope((String) arg.get("SIT_CD"), (String) arg.get("DGR_CONT_SEQ")));
        return arg;
    }

    /** 계약 행이 세션 법인 범위 안인지 다시 본다 — 범위 밖이면 ACCESS_DENIED · 반환 = 그 계약의 법인(행이 없으면 null — 없는 계약은 SP 가 판정). */
    private String requireCorpScope(String sitCd, String dgrContSeq) {
        Map<String, Object> arg = new HashMap<>();
        arg.put("SIT_CD", sitCd);
        arg.put("DGR_CONT_SEQ", dgrContSeq);
        String corp = mapper.selectContCorpCd(arg);
        AccessContext ac = AccessContextHolder.getContext();
        boolean unrestricted = ac != null && ac.getDataScopeIntent() != null && ac.getDataScopeIntent().kind() == DataScopeIntent.Kind.UNRESTRICTED;
        if (corp != null && !unrestricted && !corp.equals(UserContextHolder.getCurrentCompanyId())) {
            throw new BizError("ACCESS_DENIED");
        }
        return corp;
    }

    /** 빈 · 공백 문자열을 null 로 바꾼 사본 — SP 인자는 빈 값을 NULL 로 받고 숫자 칸은 '' 면 JDBC 가 깨진다. */
    private Map<String, Object> blankToNull(Map<String, Object> src) {
        Map<String, Object> out = new HashMap<>();
        for (Map.Entry<String, Object> e : src.entrySet()) {
            Object v = e.getValue();
            out.put(e.getKey(), v instanceof String str && str.isBlank() ? null : v);
        }
        return out;
    }

    private Map<String, Object> stamp(Map<String, Object> row) {
        return AuditSupport.stamp(MapSupport.emptyToNull(new HashMap<>(row)));
    }
}
