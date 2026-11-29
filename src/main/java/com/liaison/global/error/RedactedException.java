package com.liaison.global.error;

/**
 * 로그에 남길 예외 사본. 예외 종류와 스택은 그대로 두고 메시지는 지운다.
 *
 * <p>예외 메시지에는 입력값이 섞일 수 있다(예: DB 제약 위반 메시지에 실린 값). 로그에 남기지 않는 것은 공통 문서
 * CODE_CONVENTIONS 4장을 따른다. 메시지 자리에는 원래 예외의 클래스 이름만 둔다. 원인 예외(cause)도 같은 방식으로 바꾼다.
 */
final class RedactedException extends RuntimeException {

    /** 원인 예외가 서로를 가리키는 경우에도 끝나도록 깊이를 제한한다. */
    private static final int MAX_CAUSE_DEPTH = 10;

    private RedactedException(Throwable source, RedactedException redactedCause) {
        super(source.getClass().getName(), redactedCause, false, true);
        setStackTrace(source.getStackTrace());
    }

    static RedactedException of(Throwable source) {
        return of(source, 0);
    }

    private static RedactedException of(Throwable source, int depth) {
        Throwable cause = source.getCause();
        RedactedException redactedCause =
                (cause != null && cause != source && depth < MAX_CAUSE_DEPTH) ? of(cause, depth + 1) : null;
        return new RedactedException(source, redactedCause);
    }
}
