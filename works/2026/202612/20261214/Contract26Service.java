package hmplus.erp.so.sob.service;

import hmplus.erp.so.sob.mapper.Contract26Mapper;
import hmplus.erp.common.conv.AuditSupport;
import hmplus.erp.common.support.MapSupport;
import hmplus.erp.sys.base.SpModeSupport;
import hmplus.framework.core.datasource.UseDataSource;
import hmplus.framework.core.dto.GridSaveRequest;
import hmplus.framework.core.service.ConfigService;
import hmplus.framework.core.service.cud.CudEngine;
import hmplus.framework.core.service.cud.MapCudPort;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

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

    private Map<String, Object> stamp(Map<String, Object> row) {
        return AuditSupport.stamp(MapSupport.emptyToNull(new HashMap<>(row)));
    }
}
