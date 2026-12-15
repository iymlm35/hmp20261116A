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
 * <p>틀: erp docs/dev-guide/templates/java/controller.</p>
 *
 * @since 2026-12-11
 */
@RestController
@RequestMapping("/sob")
@RequiredArgsConstructor
public class Contract26Controller {

    private final Contract26Service service;

    // ======== 조회 ========

    /**
     * 목록 조회.
     *
     * @param params 조회 조건
     * @return 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26")
    public Result<List<Map<String, Object>>> getGrd_Contract26(@RequestBody Map<String, Object> params) {
        return Result.of(service.list(params));
    }

    /**
     * 변경계약 탭 조회
     *
     * @param params
     * @return 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26ChgCont")
    public Result<List<Map<String, Object>>> getGrd_Contract26ChgCont(@RequestBody Map<String, Object> params) {
        return Result.of(service.listChgCont(params));
    }

    /**
     * 공동도급사 조회
     *
     * @param params
     * @return 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26Joint")
    public Result<List<Map<String, Object>>> getGrd_Contract26Joint(@RequestBody Map<String, Object> params) {
        return Result.of(service.listJoint(params));
    }

    /**
     * 발주처/원도급사 조회
     *
     * @param params
     * @return 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26Cust")
    public Result<List<Map<String, Object>>> getGrd_Contract26Cust(@RequestBody Map<String, Object> params) {
        return Result.of(service.listCustInfo(params));
    }

    /**
     * 보증증권 조회
     *
     * @param params
     * @return 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26GntScrts")
    public Result<List<Map<String, Object>>> getGrd_Contract26GntScrts(@RequestBody Map<String, Object> params) {
        return Result.of(service.listGntScrts(params));
    }

    /**
     * 채권정보 조회
     *
     * @param params
     * @return 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26BndInfo")
    public Result<List<Map<String, Object>>> getGrd_Contract26BndInfo(@RequestBody Map<String, Object> params) {
        return Result.of(service.listBndInfo(params));
    }

    /**
     * 현장선택 조회
     *
     * @param params
     * @return 목록
     */
    @Auth(authLevel = 1)
    @PostMapping("/getGrd_Contract26SiteSel")
    public Result<List<Map<String, Object>>> getGrd_Contract26SiteSel(@RequestBody Map<String, Object> params) {
        return Result.of(service.listSiteSel(params));
    }

    /**
     * 첨부파일 코드 조회.
     *
     * @param params
     * @return
     */
    @Auth(authLevel = 1)
    @PostMapping("/getFrm_Contract26Atfl")
    public Result<Map<String, Object>> getFrm_Contract26Atfl(@RequestBody Map<String, Object> params) {
        return Result.of(service.getAtflGrp(params));
    }

    // ======== 저장 ========

    /**
     * 계약정보 폼 저장
     *
     * @param
     * @return
     */
    @Auth(authLevel = 2)
    @PostMapping("/setFrm_Contract26")
    public Result<Map<String, Object>> setFrm_Contract26(@RequestBody Map<String, Object> body) {
        return Result.of(service.saveForm(body)).success("SAVE_COMPLETE");
    }

    /**
     * 공동도급사 그리드 저장
     *
     * @param
     * @return
     */
    @Auth(authLevel = 2)
    @PostMapping("/setGrd_Contract26Joint")
    public Result<Void> setGrd_Contract26Joint(@RequestBody GridSaveRequest<Map<String, Object>> req) {
        service.saveJoint(req);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 발주처/원도급사 그리드 저장
     *
     * @param req 변경 행
     * @return
     */
    @Auth(authLevel = 2)
    @PostMapping("/setGrd_Contract26Cust")
    public Result<Void> setGrd_Contract26Cust(@RequestBody GridSaveRequest<Map<String, Object>> req) {
        service.saveCustInfo(req);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 보증증권 그리드 저장
     *
     * @param
     * @return
     */
    @Auth(authLevel = 2)
    @PostMapping("/setGrd_Contract26GntScrts")
    public Result<Void> setGrd_Contract26GntScrts(@RequestBody GridSaveRequest<Map<String, Object>> req) {
        service.saveGntScrts(req);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 채권정보 그리드 저장
     *
     * @param
     * @return
     */
    @Auth(authLevel = 2)
    @PostMapping("/setGrd_Contract26BndInfo")
    public Result<Void> setGrd_Contract26BndInfo(@RequestBody GridSaveRequest<Map<String, Object>> req) {
        service.saveBndInfo(req);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }

    /**
     * 진행상태 변경
     *
     * @param
     * @return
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
     * @param
     * @return
     */
    @Auth(authLevel = 2)
    @PostMapping("/setFrm_Contract26Atfl")
    public Result<Void> setFrm_Contract26Atfl(@RequestBody Map<String, Object> body) {
        service.saveAtfl(body);
        return Result.<Void>of().success("SAVE_COMPLETE");
    }
}
