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

    /** 계약정보 : 목록(조회 조건) */
    List<Map<String, Object>> selectList(Map<String, Object> parm);

    /** 계약정보 : 한 건(키) */
    Map<String, Object> selectOne(Map<String, Object> parm);

    /** 계약정보 : 추가 */
    int insert(Map<String, Object> parm);

    /** 계약정보 : 수정 — 0 이면 없는 행 */
    int update(Map<String, Object> parm);

    /** 계약정보 : 삭제 */
    int delete(Map<String, Object> parm);

    /** 변경계약정보 : 목록(마스터 키 SIT_CD · DGR_CONT_SEQ) */
    List<Map<String, Object>> selectListDtl(Map<String, Object> parm);

    /** 변경계약정보 : 추가 */
    int insertDtl(Map<String, Object> parm);

    /** 변경계약정보 : 수정 */
    int updateDtl(Map<String, Object> parm);

    /** 변경계약정보 : 삭제 */
    int deleteDtl(Map<String, Object> parm);

    /** 변경계약정보 : 마스터 한 행의 디테일 모두 삭제(마스터 삭제 전) */
    int deleteAllDtl(Map<String, Object> parm);

    /** 계약정보 폼 저장 : SP VPLUS40.PSOC_CONTRACT_S 호출(WRK_TP I · U · D) */
    int callContractS(Map<String, Object> parm);

    /** 계약정보 : 법인코드(법인 범위 재검사용) */
    String selectContCorpCd(Map<String, Object> parm);

    /** 계약정보 : 서버 채움 칸 { CONT_PRGS_STATS · CTP_DIV · SCNT_YN } 현재 값 */
    Map<String, Object> selectContKeep(Map<String, Object> parm);

    /** 계약정보 : 신규 채번 현장코드(방금 넣은 행) */
    String selectNewSitCd(Map<String, Object> parm);

    /** 변경계약 탭 조회 : SP VPLUS40.PSOC_CHG_CONT_TAB_Q 호출(AS-IS get_ContractChgCont · 인자 7) */
    List<Map<String, Object>> selectChgCont(Map<String, Object> parm);

    /** 공동도급사 조회 : SP VPLUS40.PSOC_JOINT_INFO_Q 호출(AS-IS get_ContractJoint · 인자 7) */
    List<Map<String, Object>> selectJoint(Map<String, Object> parm);

    /** 발주처/원도급사(WRK_TP Q) · 감리/설계(Q1) 조회 : SP VPLUS40.PSOC_CUST_INFO_Q 호출(AS-IS get_ContractCustInfo · 인자 7) */
    List<Map<String, Object>> selectCustInfo(Map<String, Object> parm);

    /** 보증증권 조회 : SP VPLUS40.PSOC_GNT_SCRTS_Q 호출(AS-IS get_ContractGntScrts · 인자 7) */
    List<Map<String, Object>> selectGntScrts(Map<String, Object> parm);

    /** 채권정보 조회 : SP VPLUS40.PSOC_BND_INFO_Q 호출(AS-IS get_ContractBndInfo · 인자 7) */
    List<Map<String, Object>> selectBndInfo(Map<String, Object> parm);

    /** 현장선택 조회 : SP VPLUS40.PSOC_DEPT_Q 호출(AS-IS get_ContractSiteSel · 인자 7) */
    List<Map<String, Object>> selectSiteSel(Map<String, Object> parm);

    /** 첨부파일 코드 조회(AS-IS get_ContractAtfl · 평 SQL) — { ATFL_GRP } 한 행 */
    Map<String, Object> selectAtflGrp(Map<String, Object> parm);

    /** 공동도급사 저장 : SP VPLUS40.PSOC_JOINT_INFO_S 호출(AS-IS set_ContractJoint · WRK_TP I · U · D · 인자 19) */
    int callJointS(Map<String, Object> parm);

    /** 발주처/원도급사 저장 : SP VPLUS40.PSOC_CUST_INFO_S 호출(AS-IS set_ContractCustInfo · WRK_TP I · U · D · 인자 17) */
    int callCustInfoS(Map<String, Object> parm);

    /** 보증증권 저장 : SP VPLUS40.PSOC_GNT_SCRTS_S 호출(AS-IS set_ContractGntScrts · WRK_TP I · U · D · 인자 37) */
    int callGntScrtsS(Map<String, Object> parm);

    /** 채권정보 저장 : SP VPLUS40.PSOC_BND_INFO_S 호출(AS-IS set_ContractBndInfo · WRK_TP I · U · D · 인자 33) */
    int callBndInfoS(Map<String, Object> parm);

    /** 첨부파일 저장(AS-IS set_ContractAtfl · set_ContractAtflF 를 합침) — 0 이면 없는 행 */
    int updateAtfl(Map<String, Object> parm);

    /** 결재번호 저장(AS-IS set_ContSoAprvInfo) — 서버 안에서만 부른다 · 0 이면 없는 행 */
    int updateAprvNo(Map<String, Object> parm);

    /** 진행상태 변경 : SP VPLUS40.PSOC_CONTRACT_W 호출(AS-IS set_ContractPrg · WRK_TP DGR_CONT · CONT_CMPL · CONT_CNC · CONT_END · 인자 13) */
    int callContractW(Map<String, Object> parm);

    /** 결재정보 조회(AS-IS get_ContSoAprvInfo) — { APRV_NO · APRV_NO_GW · APRV_STATS } 한 행 */
    Map<String, Object> selectAprvInfo(Map<String, Object> parm);

    /** 전자결재 본문 조회 : SP VPLUS40.PSOC_CONTRACT_GW_Q 호출(AS-IS get_ContSoAprv · 인자 4) */
    List<Map<String, Object>> selectAprvBody(Map<String, Object> parm);
}
