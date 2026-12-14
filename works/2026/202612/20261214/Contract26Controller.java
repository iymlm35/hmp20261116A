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
}
