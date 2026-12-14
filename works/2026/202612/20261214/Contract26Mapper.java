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
}
