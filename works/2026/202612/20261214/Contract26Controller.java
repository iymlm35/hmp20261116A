package hmplus.erp.so.sob.controller;

import hmplus.erp.so.sob.service.Contract26Service;
import hmplus.framework.core.annotation.Auth;
import hmplus.framework.core.dto.GridSaveRequest;
import hmplus.framework.core.dto.Result;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

/**
 * contract26(contract26) 컨트롤러 — 화면 유형 GRID2_FORM · 주소 첫 마디 = 권한 서비스 ID · 전부 POST · 조회 authLevel 1 · 저장 2.
 *
 * <p>기반 Contract26Service 만 주입한다 — SP 판(Contract26SpService)은 CONFIG impl.mode.service.hmplus.erp.so.sob.service.Contract26Service=SP 일 때
 * 서비스 층에서 갈린다(TB-J27). 틀: erp docs/dev-guide/templates/java/controller.</p>
 *
 * @since 2026-12-11
 */
@RestController
@RequestMapping("/sob")
@RequiredArgsConstructor
public class Contract26Controller {

    private final Contract26Service service;

    /**
     * 목록 조회.
     *
     * @param parm 조회 조건
     * @return 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26")
    public Result<List<Map<String, Object>>> getGrd_Contract26(@RequestBody Map<String, Object> parm) {
        return Result.of(service.list(parm));
    }

    /**
     * 목록 그리드 저장(삭제 → 수정 → 추가).
     *
     * @param req 변경 행
     * @return 저장 완료 안내
     */
    @Auth(authLevel = 2)
    @PostMapping("/setGrd_Contract26")
    public Result<Void> setGrd_Contract26(@RequestBody GridSaveRequest<Map<String, Object>> req) {
        service.save(req);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 변경계약정보 조회(마스터 키 SIT_CD · DGR_CONT_SEQ).
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ }
     * @return 디테일 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26Dtl")
    public Result<List<Map<String, Object>>> getGrd_Contract26Dtl(@RequestBody Map<String, Object> parm) {
        return Result.of(service.listDtl(parm));
    }

    /**
     * 변경계약정보 그리드 저장.
     *
     * @param req 변경 행
     * @return 저장 완료 안내
     */
    @Auth(authLevel = 2)
    @PostMapping("/setGrd_Contract26Dtl")
    public Result<Void> setGrd_Contract26Dtl(@RequestBody GridSaveRequest<Map<String, Object>> req) {
        service.saveDtl(req);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 계약정보 폼 저장(I · U · D) — SP VPLUS40.PSOC_CONTRACT_S.
     *
     * @param body 폼 한 건(대문자 칼럼 키) + WRK_TP(I · U · D)
     * @return { SIT_CD · DGR_CONT_SEQ }
     */
    @Auth(authLevel = 2)
    @PostMapping("/setFrm_Contract26")
    public Result<Map<String, Object>> setFrm_Contract26(@RequestBody Map<String, Object> body) {
        return Result.of(service.saveForm(body)).info("SAVE_COMPLETE");
    }

    /**
     * 변경계약 탭 조회 — SP PSOC_CHG_CONT_TAB_Q.
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ }
     * @return 변경계약 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26ChgCont")
    public Result<List<Map<String, Object>>> getGrd_Contract26ChgCont(@RequestBody Map<String, Object> parm) {
        return Result.of(service.listChgCont(parm));
    }

    /**
     * 공동도급사 조회 — SP PSOC_JOINT_INFO_Q.
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ }
     * @return 공동도급사 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26Joint")
    public Result<List<Map<String, Object>>> getGrd_Contract26Joint(@RequestBody Map<String, Object> parm) {
        return Result.of(service.listJoint(parm));
    }

    /**
     * 발주처/원도급사(WRK_TP Q · 기본) · 감리/설계(Q1) 조회 — SP PSOC_CUST_INFO_Q.
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ · WRK_TP }
     * @return 거래처 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26Cust")
    public Result<List<Map<String, Object>>> getGrd_Contract26Cust(@RequestBody Map<String, Object> parm) {
        return Result.of(service.listCustInfo(parm));
    }

    /**
     * 보증증권 조회 — SP PSOC_GNT_SCRTS_Q.
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ }
     * @return 보증증권 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26GntScrts")
    public Result<List<Map<String, Object>>> getGrd_Contract26GntScrts(@RequestBody Map<String, Object> parm) {
        return Result.of(service.listGntScrts(parm));
    }

    /**
     * 채권정보 조회 — SP PSOC_BND_INFO_Q.
     *
     * @param parm { SIT_CD · DGR_CONT_SEQ }
     * @return 채권정보 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26BndInfo")
    public Result<List<Map<String, Object>>> getGrd_Contract26BndInfo(@RequestBody Map<String, Object> parm) {
        return Result.of(service.listBndInfo(parm));
    }

    /**
     * 현장선택 조회 — SP PSOC_DEPT_Q.
     *
     * @param parm { SRCH_CORP_CD · SRCH_STE_NM }
     * @return 현장 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26SiteSel")
    public Result<List<Map<String, Object>>> getGrd_Contract26SiteSel(@RequestBody Map<String, Object> parm) {
        return Result.of(service.listSiteSel(parm));
    }

    /**
     * 첨부파일 코드 조회.
     *
     * @param parm { CORP_CD · SIT_CD · DGR_CONT_SEQ }
     * @return { ATFL_GRP }
     */
    @Auth(authLevel = 1)
    @PostMapping("/getFrm_Contract26Atfl")
    public Result<Map<String, Object>> getFrm_Contract26Atfl(@RequestBody Map<String, Object> parm) {
        return Result.of(service.getAtflGrp(parm));
    }

    /**
     * 결재정보 조회(한 행).
     *
     * @param parm { CORP_CD · SIT_CD · DGR_CONT_SEQ }
     * @return { APRV_NO · APRV_NO_GW · APRV_STATS }
     */
    @Auth(authLevel = 1)
    @PostMapping("/getFrm_Contract26Aprv")
    public Result<Map<String, Object>> getFrm_Contract26Aprv(@RequestBody Map<String, Object> parm) {
        return Result.of(service.getAprvInfo(parm));
    }

    /**
     * 전자결재 본문 조회 — SP PSOC_CONTRACT_GW_Q.
     *
     * @param parm { CORP_CD · SIT_CD · DGR_CONT_SEQ }
     * @return 결과 집합
     */
    @Auth(authLevel = 1)
    @PostMapping("/getFrm_Contract26AprvBody")
    public Result<List<Map<String, Object>>> getFrm_Contract26AprvBody(@RequestBody Map<String, Object> parm) {
        return Result.of(service.listAprvBody(parm));
    }

    /**
     * 공동도급사 그리드 저장(삭제 → 수정 → 추가) — SP PSOC_JOINT_INFO_S.
     *
     * @param req 변경 행(행마다 SIT_CD · DGR_CONT_SEQ 포함)
     * @return 저장 완료 안내
     */
    @Auth(authLevel = 2)
    @PostMapping("/setGrd_Contract26Joint")
    public Result<Void> setGrd_Contract26Joint(@RequestBody GridSaveRequest<Map<String, Object>> req) {
        service.saveJoint(req);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 발주처/원도급사 그리드 저장(삭제 → 수정 → 추가) — SP PSOC_CUST_INFO_S.
     *
     * @param req 변경 행(행마다 SIT_CD · DGR_CONT_SEQ 포함)
     * @return 저장 완료 안내
     */
    @Auth(authLevel = 2)
    @PostMapping("/setGrd_Contract26Cust")
    public Result<Void> setGrd_Contract26Cust(@RequestBody GridSaveRequest<Map<String, Object>> req) {
        service.saveCustInfo(req);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 보증증권 그리드 저장(삭제 → 수정 → 추가) — SP PSOC_GNT_SCRTS_S.
     *
     * @param req 변경 행(행마다 SIT_CD · DGR_CONT_SEQ 포함)
     * @return 저장 완료 안내
     */
    @Auth(authLevel = 2)
    @PostMapping("/setGrd_Contract26GntScrts")
    public Result<Void> setGrd_Contract26GntScrts(@RequestBody GridSaveRequest<Map<String, Object>> req) {
        service.saveGntScrts(req);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 채권정보 그리드 저장(삭제 → 수정 → 추가) — SP PSOC_BND_INFO_S.
     *
     * @param req 변경 행(행마다 SIT_CD · DGR_CONT_SEQ 포함)
     * @return 저장 완료 안내
     */
    @Auth(authLevel = 2)
    @PostMapping("/setGrd_Contract26BndInfo")
    public Result<Void> setGrd_Contract26BndInfo(@RequestBody GridSaveRequest<Map<String, Object>> req) {
        service.saveBndInfo(req);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 진행상태 변경 — SP PSOC_CONTRACT_W(WRK_TP DGR_CONT · CONT_CMPL · CONT_CNC · CONT_END).
     *
     * @param body { WRK_TP · SIT_CD · DGR_CONT_SEQ · CONT_DT · CONT_DIV · SCNT_YN }
     * @return 저장 완료 안내
     */
    @Auth(authLevel = 2)
    @PostMapping("/setFrm_Contract26Prg")
    public Result<Void> setFrm_Contract26Prg(@RequestBody Map<String, Object> body) {
        service.saveProgress(body);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 첨부 그룹 저장.
     *
     * @param body { SIT_CD · DGR_CONT_SEQ · ATFL_GRP }
     * @return 저장 완료 안내
     */
    @Auth(authLevel = 2)
    @PostMapping("/setFrm_Contract26Atfl")
    public Result<Void> setFrm_Contract26Atfl(@RequestBody Map<String, Object> body) {
        service.saveAtfl(body);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }
}
