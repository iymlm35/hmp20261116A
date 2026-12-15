package hmplus.erp.so.sob.mapper;

import org.apache.ibatis.annotations.Mapper;

import java.util.List;
import java.util.Map;

/**
 * contract26(contract26) Mapper — JAVA 판 SQL(mybatis/mapper/erp-sob-contract26.xml) · Contract26Service 가 부른다.
 *
 * @since 2026-12-11
 */
@Mapper
public interface Contract26Mapper {

    // ======== 조회 ========

    /** 계약정보 */
    List<Map<String, Object>> selectList(Map<String, Object> parm);

    /** 변경계약정보 */
    List<Map<String, Object>> selectListDtl(Map<String, Object> parm);

    /** 계약정보의 법인코드 */
    String selectContCorpCd(Map<String, Object> parm);

    /** 계약정보 : 서버 채움 칸 { CONT_PRGS_STATS · CTP_DIV · SCNT_YN } 현재 값 */
    Map<String, Object> selectContKeep(Map<String, Object> parm);

    /** 계약정보의 신규 채번 현장코드 */
    String selectNewSitCd(Map<String, Object> parm);

    /** 변경계약 탭 조회 : SP VPLUS40.PSOC_CHG_CONT_TAB_Q 호출 */
    List<Map<String, Object>> selectChgCont(Map<String, Object> parm);

    /** 공동도급사 조회 : SP VPLUS40.PSOC_JOINT_INFO_Q 호출 */
    List<Map<String, Object>> selectJoint(Map<String, Object> parm);

    /** 발주처/원도급사(WRK_TP Q) · 감리/설계(Q1) 조회 : SP VPLUS40.PSOC_CUST_INFO_Q 호출 */
    List<Map<String, Object>> selectCustInfo(Map<String, Object> parm);

    /** 보증증권 조회 : SP VPLUS40.PSOC_GNT_SCRTS_Q 호출 */
    List<Map<String, Object>> selectGntScrts(Map<String, Object> parm);

    /** 채권정보 조회 : SP VPLUS40.PSOC_BND_INFO_Q 호출 */
    List<Map<String, Object>> selectBndInfo(Map<String, Object> parm);

    /** 현장선택 조회 : SP VPLUS40.PSOC_DEPT_Q 호출 */
    List<Map<String, Object>> selectSiteSel(Map<String, Object> parm);

    /** 첨부파일 코드 조회 */
    Map<String, Object> selectAtflGrp(Map<String, Object> parm);

    /** 결재정보 조회 */
    Map<String, Object> selectAprvInfo(Map<String, Object> parm);

    /** 전자결재 본문 조회 : SP VPLUS40.PSOC_CONTRACT_GW_Q 호출 */
    List<Map<String, Object>> selectAprvBody(Map<String, Object> parm);

    // ======== 저장 ========

    /** 변경계약정보 : 추가 */
    int insertDtl(Map<String, Object> parm);

    /** 변경계약정보 : 수정 */
    int updateDtl(Map<String, Object> parm);

    /** 변경계약정보 : 삭제 */
    int deleteDtl(Map<String, Object> parm);

    /** 계약정보 폼 저장 */
    int callContractS(Map<String, Object> parm);

    /** 공동도급사 저장 : SP VPLUS40.PSOC_JOINT_INFO_S 호출 */
    int callJointS(Map<String, Object> parm);

    /** 발주처/원도급사 저장 : SP VPLUS40.PSOC_CUST_INFO_S 호출 */
    int callCustInfoS(Map<String, Object> parm);

    /** 보증증권 저장 : SP VPLUS40.PSOC_GNT_SCRTS_S 호출 */
    int callGntScrtsS(Map<String, Object> parm);

    /** 채권정보 저장 : SP VPLUS40.PSOC_BND_INFO_S 호출 */
    int callBndInfoS(Map<String, Object> parm);

    /** 진행상태 변경 : SP VPLUS40.PSOC_CONTRACT_W 호출 */
    int callContractW(Map<String, Object> parm);

    /** 첨부파일 저장 */
    int updateAtfl(Map<String, Object> parm);

    /** 결재번호 저장 */
    int updateAprvNo(Map<String, Object> parm);
}
