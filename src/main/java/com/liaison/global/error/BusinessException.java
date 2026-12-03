package com.liaison.global.error;

/**
 * 업무 규칙 위반을 알리는 예외. 응답에는 ErrorCode의 문구만 나가고, 서버 로그에는 ErrorCode만 남는다.
 *
 * <p>두 번째 인자(개발용 설명)는 디버거·테스트에서만 본다. 응답과 로그 어디에도 나가지 않는다. 그래도 학생 이름 같은 개인정보나
 * 입력값은 넣지 않는다.
 */
public class BusinessException extends RuntimeException {

    private final ErrorCode errorCode;

    public BusinessException(ErrorCode errorCode) {
        this(errorCode, errorCode.message());
    }

    public BusinessException(ErrorCode errorCode, String developerNote) {
        super(developerNote);
        this.errorCode = errorCode;
    }

    public ErrorCode getErrorCode() {
        return errorCode;
    }
}
