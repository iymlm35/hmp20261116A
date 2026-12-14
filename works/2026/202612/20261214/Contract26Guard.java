package hmplus.erp.so.sob.service;

import hmplus.framework.core.service.cud.CudOp;
import hmplus.framework.core.service.cud.MapCudSpec;
import org.springframework.stereotype.Component;

import java.util.Map;

/**
 * contract26(contract26) 서버 재검증 — JAVA 판 · SP 판이 같이 씀(TB-J12 · 화면 필수 목록과 같은 목록).
 *
 * <p>틀: erp docs/dev-guide/templates/java/service/ZzSampleGuard.java.</p>
 *
 * @see 작업기준서 docs/work/so/00-작업기준서.md
 */
@Component
public class Contract26Guard {

    /** 계약정보 필수 칸 — 오류 문구의 칸 이름 = 라벨 CONTRACT26_<칸>(라벨 SQL 에 등록). */
    private final MapCudSpec master = new MapCudSpec().labelPrefix("CONTRACT26_")
            .require("SIT_CD")
            .require("DGR_CONT_SEQ")
            .require("CORP_CD");

    /** 변경계약정보 필수 칸. */
    private final MapCudSpec detailDtl = new MapCudSpec().labelPrefix("CONTRACT26_")
            .require("SIT_CD")
            .require("DGR_CONT_SEQ")
            .require("CHG_CONT_SEQ")
            .require("CORP_CD");

    /** 탭 그리드(공동도급 · 발주처 · 보증증권 · 채권) 부모 키 — 삭제 행에도 필요(행마다 어느 계약인지 알아야 법인 검사·SP 호출 가능). */
    private final MapCudSpec child = new MapCudSpec().labelPrefix("CONTRACT26_")
            .require("SIT_CD")
            .require("DGR_CONT_SEQ");

    /**
     * 계약정보 한 행 검사.
     *
     * @param row 행(WRK_TP I · U · D)
     */
    public void checkMaster(Map<String, Object> row) {
        check(master, row);
    }

    /**
     * 변경계약정보 한 행 검사.
     *
     * @param row 행(WRK_TP I · U · D)
     */
    public void checkDtl(Map<String, Object> row) {
        check(detailDtl, row);
    }

    /**
     * 탭 그리드 한 행의 부모 키(SIT_CD · DGR_CONT_SEQ) 검사 — WRK_TP D 도 검사한다.
     *
     * @param row 행
     */
    public void checkChild(Map<String, Object> row) {
        child.check(row, CudOp.INSERT);
    }

    private void check(MapCudSpec spec, Map<String, Object> row) {
        String tp = String.valueOf(row.get("WRK_TP"));
        if ("D".equals(tp)) {
            return;
        }
        spec.check(row, "U".equals(tp) ? CudOp.UPDATE : CudOp.INSERT);
    }
}
