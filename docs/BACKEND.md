# 백엔드 규칙 (liaison-back)

- **담당:** 백엔드 코드 소유자(`.github/CODEOWNERS`). 각자 맡은 파트를 직접 고칩니다. 고칠 때는 PR로 올리고 백엔드 코드 소유자가 승인합니다.
- **공통 문서가 먼저입니다.** 모든 파트가 지킬 규칙은 `docs/common/`(liaison-docs)에 있습니다. 이 문서는 백엔드에만 해당하는 규칙을 적습니다. 공통 문서와 다르면 공통 문서를 따르고, 공통 규칙을 바꿀 일이면 liaison-docs에 PR을 올립니다.
- **공개 저장소입니다.** 사람 이름, 운영 서버 주소·계정, 탐지 기준값, 비밀값을 적지 않습니다.
- `<!-- 작성 전 -->`이 붙은 장은 아직 비어 있습니다. '꼭 넣을 것'을 채운 뒤 표시를 지웁니다.

## 1. Java 이름 규칙

공통 이름 규칙(DB 테이블·컬럼, API 필드, enum, 시각, 기본 키, 외래 키)은 `docs/common/CODE_CONVENTIONS.md` 1장을 따릅니다. 이름 자체는 `docs/common/GLOSSARY.md`가 기준입니다.

| 대상 | 규칙 | 예 |
|---|---|---|
| Java 클래스·엔티티 | PascalCase 단수 | `Membership`, `TeacherAssignment` |

- 예약어나 Java 기본 클래스와 겹치는 이름은 쓰지 않습니다. 예: 반은 `Class`가 아니라 `ClassGroup`

## 2. 패키지 구조

기능(도메인)별로 먼저 나누고, 그 안을 계층으로 나눕니다. 보안 핵심 경로를 패키지 이름으로 잡기 때문입니다(6장). 패키지 이름은 가칭이고 해당 WBS 설계 때 확정합니다. 단 보안 핵심 이름 10개(6장)는 확정입니다.

```
com.liaison
├─ global/        공통(도메인 규칙은 두지 않음)
├─ <도메인>/      auth, membership, homework …
│   ├─ controller/   HTTP 입구
│   ├─ service/      트랜잭션 경계, 권한 판정 입구
│   ├─ repository/   Spring Data JPA
│   ├─ domain/       엔티티·enum·값 객체
│   └─ dto/          요청·응답 record (request/, response/)
├─ client/        바깥 서비스 연결
└─ scheduler/     학원을 넘나드는 예약 작업(보안 핵심)
```

### 계층 규칙
- **controller:** 요청 검증(`@Valid`)과 service 호출만 합니다. 엔티티를 응답으로 내보내지 않고 응답 DTO로 바꿉니다.
- **service:** 트랜잭션 경계입니다. 권한 판정도 service 입구에서 합니다(`permission`, 4장).
  - 학원 범위 값(`app.org_ids`·`app.user_id`)은 트랜잭션이 시작될 때 `global/security`의 공통 처리가 넣습니다. service 코드가 `set_config`를 직접 부르지 않습니다.
- **repository:** 학원 데이터를 다루는 메서드는 `organizationId`를 인자로 받습니다(4장).
- **도메인 사이:** 다른 도메인이 필요하면 그 도메인의 service를 부릅니다. 다른 도메인의 repository를 직접 쓰지 않고, 순환 참조를 만들지 않습니다. 예외는 `scheduler`입니다(아래).
- 이 규칙은 아키텍처 테스트로 확인합니다. 테스트는 `global/security`에 둡니다. 범위는 1.0.x 설계 때 정합니다.

### `global`
| 패키지 | 두는 것 |
|---|---|
| `global/error` | `ErrorCode`, `BusinessException`, `GlobalExceptionHandler`. 예외는 여기 한 곳에서 응답으로 바꿉니다(3장) |
| `global/response` | `ApiResponse` |
| `global/time` | 주입 `Clock`(`ClockConfig`), 한국 시간 업무 계산(`AppTime`)(7장) |
| `global/text` | 글 입력 NFC 정규화 유틸. JSON 본문, 쿼리·경로 값, 일괄 등록 파서가 모두 이 유틸 하나를 씁니다 |
| `global/config` | Jackson(문자열 NFC 역직렬화기), 쿼리·경로 값 NFC 변환(`Converter`), JPA(`open-in-view=false`), 웹 설정 |
| `global/release` | 출시 버전 게이트 표시와 검사, 기능 스위치 읽기, 메뉴 목록(9장, 1.0.46 설계 때) |
| `global/security` | **보안 핵심.** Spring Security 설정, 서버 세션·쿠키, 요청마다 학원 범위 정하기, RLS 값 넣기, 운영 시작 검사, 아키텍처 테스트 |

### 도메인
| 패키지 | 맡는 것 | 처음 버전 |
|---|---|---|
| `auth` ● | 소셜 로그인(`auth/social`), 가입 진행 상태(`auth/signup`), 세션 시작·끝, 패스키, 인증 앱 OTP, 인증 승인 요청 | v1.0 |
| `user` | 계정, 기기 토큰, 계정 삭제 요청 받기 | v1.0 |
| `organization` | 학원, 학원 설정·대표번호, 요금제·잠금, 해지 요청 기록 | v1.0 |
| `membership` ● | 소속·역할·상태, 초대 링크, 원장 승인, 담당 배정·책임 넘김, 보호자 연결(`membership/guardian`), 인수인계(`membership/handover`) | v1.0 |
| `permission` ● | 역할·같은 과목 담당 권한 판정 도우미. 클래스·메서드 이름은 1.0.24a 설계 때 | v1.0 |
| `consent` ● | 동의서 문서·항목, 개인정보 동의, 약관 동의, 선생님 가입 고지, 14세 미만 서면 동의, 위탁 문서 동의(`consent/agreement`) | v1.0 |
| `accesslog` ● | 접근 기록(남기는 위치는 1.0.24b 설계 때) | v1.0 |
| `audit` ● | 권한 변경 기록, 기능 스위치·켠 버전 목록 변경 기록 | v1.0 |
| `deletion` ● | 삭제 실행 기록·지운 ID 목록, 삭제 예정일 계산과 보관 기간 표(`deletion/retention`) | v1.0 |
| `privacy` | 열람·정정·삭제·처리정지 요청, 학생 데이터 내보내기 | v1.0 |
| `homework` · `submission` · `performance` · `textbook` · `notification` · `operator` | 숙제 · 제출 · 수행 기록 · 교재·진도 · 알림·알림함 · 운영자 안내·운영자 전용 API | v1.0 |
| `exam` · `memo` · `counseling` · `atrisk` · `dashboard` · `classgroup` · `notice` | 시험 점수 · 선생님 메모 · 상담 · 주의 학생 · 대시보드 · 반 · 공지 | v1.1~v1.3 |
| `report` · `schedule` · `attendance` · `screening` · `analysis` · `message` | PDF 리포트 · 공유 일정 · 출결 · AI 판독 · 유형 분석 · 메시지 | v2.2~v3.2 |

- ●는 보안 핵심입니다(6장).
- 즉시 삭제(원장 거절, 취소된 숙제의 사진, 만 14세 미만 등)는 그 도메인이 합니다. 지운 ID 기록만 `deletion`을 한 방향으로 부릅니다.
- 학원 기기 인증의 위치(`auth/device` 또는 `attendance`)는 2.3.1 설계 때 정합니다.

### `client`
| 패키지 | 맡는 것 |
|---|---|
| `client/push` | 앱 푸시(FCM), 웹 푸시 |
| `client/storage` | 사진 저장소 서명 주소 |
| `client/ai` | 외부 AI(v3.0, 업체는 처리방침을 정할 때) |

- 소셜 로그인 연결은 인증이라 `auth/social`에 둡니다(보안 핵심).
- 바깥으로 보내는 값의 개인정보 규칙(푸시 고정 문구 등)은 부르는 service가 지킵니다.

### `scheduler`
- 학원을 넘나드는 예약 작업만 둡니다. 별도 DB 역할·DataSource를 쓰고(4장), 중복 실행은 ShedLock(JDBC)으로 막습니다.
- **도메인 service·repository를 부르지 않습니다.** 그것들은 요청 경로 DataSource에 묶여 있어서, 부르면 학원 범위 값 없이 요청 역할로 가 RLS에 0행이 나옵니다.
  - `scheduler/<작업>`은 자기 repository(또는 JdbcTemplate)를 두고 별도 EntityManagerFactory·트랜잭션 관리자에 묶습니다.
  - 둘 다 쓰는 규칙(삭제 예정일 계산, 보관 기간 표 등)은 repository 없는 순수 코드로 도메인에 둡니다.
- 다른 패키지가 예약 작업 DataSource를 주입받으면 아키텍처 테스트가 실패합니다.
- 예약 작업을 처음 만드는 PR에는 학원 둘을 둔 테스트를 같이 올립니다. 한 학원의 작업이 다른 학원 데이터를 지우지 않는지, 다른 학원 사람에게 알림을 보내지 않는지 봅니다. 리뷰어가 확인합니다.
- 꺼진 출시 버전의 예약 작업은 돌지 않습니다(9장).

| 패키지 | 작업 |
|---|---|
| `scheduler/config` | 별도 DataSource·EntityManagerFactory·트랜잭션 관리자, ShedLock |
| `scheduler/deletion` | 자동 삭제 |
| `scheduler/notification` | 리마인드, 미제출 통보, 미기록 알림 |
| `scheduler/atrisk` | 주의 학생 하루 판정(v1.2) |

## 3. 오류 응답 구현
<!-- 작성 전 -->
꼭 넣을 것:
- `ErrorCode` 정의 방식과 공통 예외 처리기 위치
- Problem Details(`code` 포함)를 만드는 방법. 형식은 공통 문서 2장을 따릅니다.
- 입력 검증 실패의 `errors` 목록을 만드는 방법. 입력값 자체는 싣지 않습니다.

## 4. 학원 격리·권한 구현
<!-- 작성 전 -->
꼭 넣을 것:
- 모든 조회에 학원 범위를 거는 위치(서비스 또는 리포지토리)
- 다른 학원 ID로 호출하면 404를 주는 방식
- 역할·담당(같은 과목) 권한 판정을 어디서 하는지

## 5. Flyway 마이그레이션
- **파일 이름:** `V<버전>__<무엇을_하는지>.sql`. 버전은 파일을 만든 시각을 UTC 연월일시분초 14자리로 적고, 설명은 영어 snake_case입니다. 예: `V20261123053005__create_consent_documents.sql`
  - 버전은 `date -u +%Y%m%d%H%M%S`로 얻습니다. 한국 시간이 아니라 UTC입니다(서버·DB와 같은 기준).
  - 세 자리 순번(`V001`)은 쓰지 않습니다. 두 PR이 같은 번호를 쓰는 일을 없애기 위해서입니다(운영자 결정, 11/23).
  - Flyway `out-of-order`는 끈 채로 둡니다(기본값). 새 DB(CI·로컬)·개발 서버·운영이 모두 같은 순서로 적용해야 하기 때문입니다.
  - 그래서 main에 내 파일보다 늦은 버전이 먼저 병합되면, 병합 전에 PR 브랜치를 main으로 갱신하고 내 파일 이름의 시각을 지금 시각으로 바꿉니다. 아직 병합하지 않은 파일이라 체크섬 문제가 없습니다.
    - 내 PC DB에 그 파일을 이미 적용했다면 이름을 바꾼 뒤 Flyway 검증이 실패합니다(옛 버전은 파일이 없고 새 버전은 대기). 내 PC DB를 지우고 다시 만듭니다(`docker compose down -v` 뒤 다시 띄움). 가짜 데이터만 있는 내 PC DB에만 하는 일이고, 개발 서버·운영 DB에는 병합된 파일만 들어가므로 이 일이 생기지 않습니다.
  - main에 병합된 파일은 이름도 내용도 고치지 않습니다(Flyway 체크섬이 깨짐). 고칠 일은 새 파일로 합니다.
  - 자동 검사: 테스트(`MigrationFileNameTest`)가 이름 형식, 실제로 있는 날짜·시각인지, 지금보다 미래가 아닌지, 버전이 겹치지 않는지 봅니다. CI는 PR이 더한 파일의 버전이 main의 마지막 버전보다 뒤인지 봅니다.

<!-- 작성 전 -->
꼭 넣을 것:
- **출시 전 기능은 기존 테이블을 바꿀 때 더하기만 합니다.** 빈 값 허용 컬럼 추가만 하고, 이미 있는 컬럼을 지우거나 뜻을 바꾸지 않습니다. 마이그레이션은 운영에도 적용되기 때문입니다(AI_RULES 2-7).
- 되돌릴 수 없는 변경(DROP, 대량 UPDATE·DELETE)을 쓸 때의 확인 절차

## 6. 보안 핵심 경로

권한·격리, 동의, 자동 삭제, 접근 기록과 로그 설정, DB 마이그레이션이 대상입니다.

- **경로**
  - `src/main/resources/db/migration/`, `src/main/resources/logback*.xml`
  - 아래 이름 10개의 패키지. 경로 어디에 있든 보안 핵심입니다(예: `global/security`, `scheduler/deletion`).
    `auth`, `security`, `membership`, `permission`, `consent`, `deletion`, `retention`, `accesslog`, `audit`, `scheduler`
  - 보안 핵심 코드는 이 이름 아래에만 둡니다. 보안 핵심이 아닌 코드에는 이 이름을 쓰지 않습니다.
- **승인:** 작성자가 아닌 백엔드 코드 소유자 한 명이 승인합니다. 운영자가 꼭 승인하는 곳은 월 운영자 접근 요약 하나입니다(`.github/CODEOWNERS` 머리).
  - 실제 데이터를 처리하기 전(WBS 1.3.36)에는 학원에서 일하지 않는 백엔드 코드 소유자의 승인을 다시 요구합니다.
- **라벨:** 이 경로와 그 테스트를 바꾼 PR에는 `보안-핵심` 라벨이 자동으로 붙습니다(`.github/labeler.yml`). 운영자는 운영 배포 전에 라벨이 붙은 병합 PR 목록을 봅니다.
- **테스트:** 묶음마다 JUnit 태그를 붙이고, CI 필수 검사 `security-core-tests`가 돌립니다(`./gradlew securityCoreTest`).

  | 태그 | 패키지 |
  |---|---|
  | `security-isolation` | auth, security, membership, permission, scheduler |
  | `consent` | consent |
  | `deletion` | deletion, retention |
  | `access-log` | accesslog, audit |

  - 보안 핵심 패키지를 처음 만드는 PR에는 같은 경로의 테스트 패키지(`src/test/...`)에 그 태그를 붙인 테스트를 함께 올립니다. 없으면 CI가 실패합니다. 이름이 같은 다른 패키지의 테스트로는 통과하지 않습니다.
  - 예: `scheduler/deletion`이 생기면 `src/test/.../scheduler/deletion`의 테스트에 `deletion`을 붙입니다. `security-isolation`은 `scheduler/` 아래 테스트에 있으면 됩니다. 작업마다 학원 둘 테스트가 있는지는 리뷰에서 봅니다(2장 `scheduler`).
- **목록을 바꿀 때:** 패키지를 새로 만들거나 이름을 바꾸면 이 장, `.github/CODEOWNERS`, `.github/labeler.yml`, `backend-ci.yml`의 묶음 확인을 한 PR에서 함께 고칩니다. 네 곳이 같은 목록이어야 합니다.

## 7. 시간(Clock)
<!-- 작성 전 -->
꼭 넣을 것:
- 주입받는 `Clock` 빈과 테스트에서 고정 시각으로 바꾸는 방법
- `Asia/Seoul`을 명시해 업무 시각(마감, 리마인드, 만 나이)을 계산하는 도우미 위치

## 8. 로그와 마스킹
<!-- 작성 전 -->
꼭 넣을 것:
- 로그 설정 파일 위치와 마스킹 방식. 무엇을 남기지 않는지는 공통 문서 4장을 따릅니다.
- SQL 바인딩 값이 로그에 나가지 않게 하는 설정
- 마스킹이 빠지면 실패하는 테스트

## 9. 출시 버전 게이트
<!-- 작성 전 -->
꼭 넣을 것:
- API·예약 작업에 붙이는 버전 표시 방법. 이름은 WBS 1.0.46 설계 때 확정합니다.
- 꺼진 버전이면 404와 작업 정지가 되는 방식, 동의 항목을 숨기고 값을 거절하는 방식
- 표시가 빠진 API·예약 작업이 있으면 실패하는 누락 검사 테스트

## 10. 테스트

- JUnit 5 + Testcontainers(PostgreSQL 17, 운영과 같은 메이저 버전)를 씁니다.
- 테스트 이름은 한글로 행동을 적어도 됩니다. 예: `마감_10분_뒤_업로드는_거절한다`
- **학원 격리·권한은 "다른 학원 ID로 호출하면 실패" 테스트를 반드시 둡니다.**
- 시간 규칙은 경계값 테스트를 둡니다(공통 문서 3장).

<!-- 작성 전 -->
더 넣을 것:
- 테스트 종류별 위치(단위·통합)와 Testcontainers 재사용 방식
- 테스트 데이터는 누가 봐도 가짜인 값만 씁니다(AI_RULES 1-1). 시드·픽스처를 어디에 두는지

## 11. 실행 방법
<!-- 작성 전 -->
꼭 넣을 것:
- 로컬 실행(`docker compose up --build`)과 빌드·테스트(`./gradlew build`)
- 환경변수 목록. 이름만 적고, 값은 `.env.example`의 자리표시를 씁니다.
- 개발 서버 배포 흐름: PR 병합 → CI 이미지 → 개발 서버가 받아 감
