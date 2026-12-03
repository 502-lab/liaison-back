# DB 표·칸 가칭

- 공통 문서 저장소(liaison-docs)의 `GLOSSARY.md` 11장을 **글자 그대로** 옮긴 것입니다(2026-12-03, liaison-docs `f86b5ae`). 아래 '11.'로 시작하는 줄부터 끝까지가 옮긴 부분입니다.
- 이 파일이 병합된 뒤에는 DB 표·칸 가칭은 이 파일과 이 폴더의 DBML이 기준입니다. 용어집 11장은 따로 PR로 한 줄로 줄입니다. 그 사이에는 11장을 고치지 않고 이 파일만 고칩니다.
- 화면·문서에서 부르는 표준어는 계속 용어집(1~10장)을 따릅니다.
- 동의·삭제·보관·접근 기록·개인정보 요청·위탁·기능 스위치의 표·칸 값을 바꾸는 PR은 법무 대조를 받습니다.
- 옮긴 부분 안의 '1~9장 행', '보관표', '11-1' 같은 말은 용어집의 장과 행을 가리킵니다.

## 11. 데이터 표·칸 값 가칭 (ERD, 11/21)

- **용도**: ERD 명세서(동의·기록·삭제·보관·수행 기록·점수·알림·공지 파트 v0.2)에서 쓰는 표·칸 이름 가운데 용어집에 아직 없는 것을 가칭으로 둡니다. 코드 이름 규칙(테이블은 snake_case 복수)을 따르고, 확정은 해당 WBS 설계 때 합니다. 화면·문서에서 부르는 표준어는 1~9장 행을 따릅니다.
- **칸 값**: enum 값(UPPER_SNAKE, DB에는 문자열)입니다. enum 이름(PascalCase)은 설계 때 정합니다. 이미 있는 enum(`ConsentType`, `GuardianRelation`, `VerificationMethod`, `NotificationChannel`, `PerformanceResult`, `RecordState`, `AlertStatus`)과 같은 값은 여기 다시 적지 않았고, 그 일부만 쓰는 칸은 '…만'으로 적었습니다.

### 11-1. 새 표 (가칭)

| 코드 이름 (가칭) | 뜻 | 버전 | 비고 |
|---|---|---|---|
| `consent_documents` | 동의서·약관·고지·위탁 문서의 버전(서버가 내려주는 문안) | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸 값(가칭): `document_kind`(문서 종류): STUDENT_PRIVACY / GUARDIAN_PRIVACY / GUARDIAN_FORM / TERMS / PRIVACY_POLICY / PROCESSING_AGREEMENT / TEACHER_NOTICE (가칭); `change_kind`(이전 버전과 비교한 변경 종류): NOTICE_ONLY / RECONSENT_REQUIRED / OPTIONAL_ITEMS_CHANGED / UNFAVORABLE (가칭). 첫 버전은 NULL. 게시 상태 칸(가칭): `published_at`(비어 있으면 게시 전 초안)·`effective_at`(적용일). 게시한 행은 고치지 않고 새 버전을 만듭니다. 앱·동의 화면에는 게시된(`published_at`이 채워진) 버전 가운데 적용일이 지난 최신만 내려줍니다(11/22 개발) |
| `consent_document_items` | 문서별 동의 항목(필수·선택, 문구) — 동의 화면을 서버가 그리게 함 | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때 |
| `guardian_consent_forms` | 14세 미만 법정대리인 서면 동의서(원장이 입력) | v1.3 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸 값(가칭): `guardian_relation`(학생과의 관계): FATHER / MOTHER / LEGAL_GUARDIAN만; `received_channel`(받은 방법): DIRECT / PHOTO_SCAN (가칭); `verification_method`(법정대리인 확인 방법): IN_PERSON / PHONE |
| `teacher_notice_acknowledgements` | 선생님 가입 고지 확인 | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때 |
| `organization_agreements` | 위탁 문서 동의(학원 단위). 서면 v1.0부터, 웹 v1.3 | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸 값(가칭): `response`(응답): AGREED / DECLINED. DECLINED는 범위 밖 변경 서면 응답에만. default AGREED |
| `subprocessor_changes` | 재수탁자 변경 건(운영자 등록) | v1.3 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸 값(가칭): `scope`(범위): IN_SCOPE / OUT_OF_SCOPE (가칭). 판정은 법무 |
| `subprocessor_change_responses` | 재수탁자 변경에 대한 학원별 응답 | v1.3 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸 값(가칭): `response`(응답): CONFIRMED / REJECTED. 미응답은 행 없음 |
| `subprocessor_change_reminders` | 범위 밖 변경의 재안내 기록(운영자 입력) | v1.3 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸 값(가칭): `channel`(수단): EMAIL / PHONE |
| `organization_terminations` | 학원 해지 요청(학원 파기 뒤에도 남는 기록) | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 종료 처리는 v1.0부터 관리 스크립트로 하고, 원장 웹 요청만 v1.3입니다. 칸 값(가칭): `reason`(해지 사유): DIRECTOR_REQUEST / LOCK_EXPIRED(잠긴 지 90일) / PILOT_NOT_CONTINUED / OPERATOR (가칭) |
| `processing_status_reports` | 처리 현황 확인서 발급 기록과 PDF 파일(학원 단위) | v1.3 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸(가칭): 학원 ID(값만)·대상 기간·발급일·원장이 처음 내려받은 시각·파일 키(PDF를 지우면 비움)·행 삭제 시각. 사람 이름은 두지 않음. PDF에도 원장·학원 담당자 이름을 넣지 않음(별지 2의 '확인' 칸은 비움). 원장은 원장 웹의 위탁 문서·처리 현황 확인서 서랍에서 PDF를 내려받고, 내려받기는 접근 기록에 남김. 보관은 보관표 '처리 현황 확인서 PDF' |
| `system_setting_changes` | 기능 스위치·켠 버전 목록 변경 기록 | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때 |
| `privacy_requests` | 열람·정정·삭제 요청 기록(원장 계정 삭제 요청 포함, 11/21 개발 확정) | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸 값(가칭): `request_type`(요청 종류): ACCESS / CORRECTION / DELETION / PROCESSING_STOP(처리정지, 11/27) / ACCOUNT_DELETION (가칭); `reject_reason_code`(거절 사유): NULL 허용, 거절일 때만 채움. LEGAL_RESTRICTION / THIRD_PARTY_RIGHTS / NO_DATA / NO_ERROR / SERVICE_REQUIRED (가칭). 종류별로 받는 코드: ACCESS는 LEGAL_RESTRICTION·THIRD_PARTY_RIGHTS·NO_DATA, CORRECTION은 NO_DATA·NO_ERROR, DELETION은 LEGAL_RESTRICTION·NO_DATA, PROCESSING_STOP은 LEGAL_RESTRICTION·NO_DATA·SERVICE_REQUIRED, ACCOUNT_DELETION은 거절 없음. 서버는 종류에 맞지 않는 코드를 거절함. 처리 메모 칸은 두지 않음(11/27 법무); `correction_item`(정정할 항목): v1.1 · NULL 허용. NAME / GRADE / BIRTH_DATE / SCHOOL_NAME / HOMEWORK / PERFORMANCE_RECORD / OTHER / RELATION(v1.3, 보호자의 학생과의 관계) (가칭). 보호자가 고를 수 있는 항목은 NAME·RELATION. 자유 입력 없음; `status`(처리 상태): PENDING / COMPLETED / REJECTED / CANCELED (가칭). ACCOUNT_DELETION에는 REJECTED가 없습니다(원장 계정 삭제 요청 행) |
| `deletion_runs` | 자동 삭제 작업 실행 기록 | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸 값(가칭): `job_type`(작업 종류): MEMBERSHIP_DATA / SUBMISSION_PHOTOS / WORKSHEET_FILES / INVITATIONS / UNAPPROVED_SIGNUPS / ORPHAN_ACCOUNTS / ORGANIZATION_PURGE / LOG_EXPIRY(기록·위탁 동의 등 보관 기간 만료) / NOTIFICATIONS(90일) / ACCOUNT_DELETION(계정 삭제 뒤 학원을 가로지르는 정리, 예: reported_user_id 비우기) / GUARDIAN_LINKS(v1.3) / SCHEDULES(v2.3) / MESSAGES(v3.2) / TUTOR_SIGNUPS(v3.3) / TEXTBOOK_FEEDBACK_TEXTS(v1.3, 교재 수정 이유·신고 설명 30일 삭제) (가칭). ACCOUNT_DELETION 작업은 바꾼 행 수를 남김; `result`(결과): SUCCEEDED / FAILED |
| `deletion_tombstones` | 지운 데이터 ID 목록(백업에서 복원한 뒤 다시 지울 대상) | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸(가칭): 대상 종류·대상 ID·학원 ID(값만)·지운 시각. FK 없음. 이름·내용·사유 없이 ID만 담고, 다시 가입 막기·통계에는 쓰지 않습니다. 백업이 7일 뒤 사라지므로 지운 날부터 8일이 지나면 자동 삭제합니다. 백업에서 복원하면 이 목록으로 삭제를 다시 돌리고, 복원한 DB는 다시 지우기를 마친 뒤에 서비스에 연결합니다(법무 L-08, 11/23). 건수 기록은 `deletion_runs`가 따로 맡고, 거기에도 사유 칸은 없습니다(작업 종류 `job_type`만) |
| `operator_announcements` | 운영자 안내(사고 대응) | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸 값(가칭): `audience_kind`(대상 범위): ALL / ORGANIZATIONS / USERS (가칭). 받는 역할은 `operator_announcement_audience_roles`에 따로 둠(11/27) |
| `operator_announcement_recipients` | 운영자 안내의 받는 사람별 발송·읽음 | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 받는 사람은 보낼 때 정해 계정마다 한 행씩 남김. 고른 역할 중 하나라도 가진 소속이 있는 계정이 대상이고, 그런 소속이 여럿이어도 1건(11/27). 범위가 ALL이고 역할 행이 없으면 소속 없는 계정을 포함한 모든 계정이 대상. 어느 소속 상태까지 받는지는 WBS 1.0.32 설계 때 정하되, 정지·삭제 예정 소속과 잠긴 학원의 소속도 받을 수 있어야 함(유출 통지 대상, 11/27 법무) |
| `operator_announcement_audience_roles` | 운영자 안내의 받는 역할(역할마다 한 행) | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 값은 `MembershipRole`의 DIRECTOR / TEACHER / STUDENT / GUARDIAN. 행이 없으면 모든 역할. `audience_kind`가 ALL·ORGANIZATIONS일 때만 두고 USERS면 두지 않음(서버 검사). `notice_audience_roles`와 같은 모양(11/27) |
| `performance_record_histories` | 수행 기록 수정 이력(확정 뒤 고친 것) | v1.1 | 가칭. 코드 이름 확정은 해당 WBS 설계 때 |
| `exams` | 시험(학원이 정한 시험명·대표 날짜) | v1.1 | 가칭. 코드 이름 확정은 해당 WBS 설계 때 |
| `teacher_memo_shares` | 인수인계로 새 담당에게 보여 주는 메모 | v1.3 | 가칭. 코드 이름 확정은 해당 WBS 설계 때 |
| `notice_audience_roles` | 일반 공지의 받는 역할 | v1.3 | 가칭. 코드 이름 확정은 해당 WBS 설계 때 |
| `notice_revisions` | 공지 수정 기록(공지 기한을 지켰다는 근거) | v1.3 | 가칭. 코드 이름 확정은 해당 WBS 설계 때 |
| `notice_reads` | 공지 읽음·배너 닫기(계정별) | v1.3 | 가칭. 코드 이름 확정은 해당 WBS 설계 때 |
| `terms_change_acknowledgements` | 바뀐 내용 안내 확인(불리한 약관 변경) | v2.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 서버·연결은 2.0.4이고 화면은 v1.0 빌드에 들어 있음. 기기 정보·IP 없음. 계정 삭제 때 함께 삭제 |
| `ai_screening_results` | AI 판독 결과(분류·신뢰도·시각만) | v3.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. AI가 만든 설명 글은 저장하지 않음. 동의 철회하면 즉시 삭제, 학생이 사진 묶음을 바꾸면 그 제출의 결과도 삭제, 프리미엄이 끝나면 숨기기만. 비교용 값의 저장 위치는 3.0.1 |
| `problem_analyses` | 유형 분석(문항 번호·정오·유형만) | v3.1 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 문제 지문은 저장하지 않음. AI 판독 동의 학생의 제출만 |
| `system_settings` | 기능 스위치·켠 버전 목록의 지금 값(1.0.45·1.0.46) | v1.0 | 가칭. 코드 이름 확정은 해당 WBS 설계 때. 칸 값(가칭): `setting_key`(설정 이름): allow_under_14 / allow_guardian / allow_ai_screening / enabled_releases. 바꿀 때마다 `system_setting_changes`에 한 행을 쌓음 |
| `retake_requests` | 재촬영 요청(숙제마다 마지막 요청만) | v3.0 | 가칭. 코드 이름 확정은 WBS 3.0.2 설계 때. 다시 요청하면 같은 행을 덮어씀(마지막 요청만 보여 줌). AI 판독 동의와 관계없이 모든 학생에게 보낼 수 있음. 다시 냈는지는 저장하지 않고 요청 시각 뒤에 확정된 제출이 있는지로 계산하고, 다시 내지 않고 마감이 지나면 그 수행 기록을 일괄 확정에서 뺌(계산). 학생 푸시는 notifications(고정 문구). 숙제·학생 데이터와 함께 삭제. 칸 값(가칭): `reason`: 사유. BLURRY / CROPPED / WRONG_PAGE (가칭: 사진이 흐려요 / 일부가 잘렸어요 / 다른 페이지예요). 글 칸 없음 |
| `message_threads` | 대화(한 학원 안에서 두 사람 사이에 하나, 보호자 대화는 자녀마다 하나) | v3.2 | 가칭. 코드 이름 확정은 WBS 3.2.1 설계 때. 학생끼리·선생님끼리·원장과 선생님 사이·다른 학원과는 만들지 않음(서버 검사). 과목마다 나누지 않음. 원장이 남의 대화를 열면 access_logs에 남기고 읽음 시각은 바꾸지 않음. 담당이 끝났거나 퇴사한 선생님 대화는 읽기만, 보호자 열람이 꺼진 동안 보호자 쪽에서 숨김(모두 계산) |
| `messages` | 메시지 한 건(글만) | v3.2 | 가칭. 코드 이름 확정은 WBS 3.2.1 설계 때. 보낸 날부터 1년. 퇴원·탈퇴·보호자 연결 해제는 30일, 학원 해지는 학원 데이터와 같이. 신고가 열려 있는 대화는 처리가 끝날 때까지 남김. 사진은 다음 버전(보호 장치 뒤)이라 칸을 두지 않음. 푸시는 고정 문구. 해지 내보내기에 넣지 않음 |
| `message_reports` | 메시지 신고(신고 하나에 한 행) | v3.2 | 가칭. 코드 이름 확정은 WBS 3.2.1 설계 때. 신고 하나에 한 행이고 받는 쪽마다 나누지 않음. 처리 상태는 원장 확인과 운영자 처리로 나눔. 원장 확인은 신고를 끝내지 않음. 원장은 자기 학원의 DIRECTOR_AND_OPERATOR 신고만 보고 확인만 함. 경고 → 정지 → 해지 단계는 operator_result = ACTION_TAKEN인 신고로만 셈(NO_ISSUE로 닫은 신고는 세지 않음). 칸 값(가칭): `category`: 신고 사유. HARASSMENT(괴롭히거나 욕해요) / CONTACT_OR_MEETING(개인 연락처나 만남을 요구해요, 운영자가 그날 먼저 처리) / OTHER(그 밖에 불편한 내용이에요) (가칭, 값 이름은 3.2.1 설계 때). 셋 중 하나만 고르고 글 칸 없음; `route`: 받는 쪽. DIRECTOR_AND_OPERATOR(일반 신고, 원장과 운영자가 둘 다 받음) / OPERATOR_ONLY(원장에 대한 신고) (가칭, 값 이름은 3.2.1 설계 때); `director_reviewed_at`: 원장 확인 시각. NULL = 확인 필요(W-D-MSG-02 확인함 버튼). 원장 목록 표시용이고 신고를 끝내지 않음. OPERATOR_ONLY면 늘 NULL; `director_reviewed_by`: 확인한 원장. → [외부] `memberships.id` 참조 예정(복합 FK). ON DELETE SET NULL (director_reviewed_by). OPERATOR_ONLY면 늘 NULL; `operator_status`: 운영자 처리 상태. OPEN / HANDLED (가칭). HANDLED가 신고가 끝나는 때; `operator_result`: 운영자 처리 결과. NO_ISSUE(문제 없음) / ACTION_TAKEN(조치함) (가칭). 신고한 사람에게는 결과를 알리지 않음; `handled_by_user_id`: 처리한 운영자. 값만 저장(FK 없음); `reported_user_id`: 신고받은 사람 계정. 값만 저장(FK 없음). 신고할 때 메시지 보낸 사람의 users.id를 넣음. 소속이 지워져도 비우지 않음(약관 제22조 조치가 계정 단위라 학원을 옮겨도 셈). 그 계정을 삭제하면 비움(계정 삭제 작업). 다시 가입하는 것을 막는 데 쓰지 않음. 위탁 문서에 운영자 자신의 이용 계약 이행으로 적음(법무 11/21); `message_id`: 신고한 메시지(받은 것 하나). → `messages.id` (복합 FK). 메시지가 지워지면 비움(ON DELETE SET NULL (message_id)). 본문은 복사하지 않음 |
| `message_blocks` | 차단(학생·보호자만) | v3.2 | 가칭. 코드 이름 확정은 WBS 3.2.1 설계 때. 다시 차단하면 같은 행의 blocked_at을 지금으로 바꾸고 unblocked_at을 비우며, 1년은 다음에 풀 때부터 새로 셈. 차단하면 원장에게 알림(원장이 차단되면 운영 콘솔 목록). 차단된 쪽에는 이유 없는 고정 문구만. `blocked_at`: 차단한 시각. 다시 차단할 때 함께 바꿈(원장 알림·화면의 차단한 때); `unblocked_at`: 차단을 푼 시각. NULL = 차단 중. 보관 1년은 이 시각부터 셈 |
| `message_settings` | 학원 연락 시간 설정(학원마다 하나) | v3.2 | 가칭. 코드 이름 확정은 WBS 3.2.1 설계 때. 끌 수 없음. 행이 없으면 처음 값으로 봄. 칸 값(가칭): `outside_hours_mode`: 연락 시간 밖 처리. SEND_SILENT(보내지되 알림 없음, 처음 값) / BLOCK(보낼 수 없음) (가칭). 23:00~06:00에는 설정과 관계없이 알림 없음 |

### 11-2. 이미 있는 표의 새 칸 값 (가칭)

| 칸 | 뜻 | 값 | 비고 |
|---|---|---|---|
| `terms_consents.client_type` | 동의한 곳 | APP / WEB | 가칭. 확정은 해당 WBS 설계 때 |
| `membership_consents.withdraw_channel` | 철회를 받은 방법 | APP / IN_PERSON / PHONE / WRITTEN / LINK_ENDED(v2.3, 보호자 연결 해제로 끝남) (가칭). 14세 미만 철회는 말·전화로도 받음 | 가칭. 확정은 해당 WBS 설계 때 |
| `access_logs.actor_type` | 행위자 종류 | USER / OPERATOR / ACADEMY_DEVICE(v2.3) / SYSTEM | 가칭. 확정은 해당 WBS 설계 때 |
| `access_logs.action` | 행위 | VIEW / CREATE / UPDATE / DELETE / EXPORT / DOWNLOAD (가칭) | 가칭. 값 목록 확정은 WBS 1.0.24b |
| `access_logs.target_type` | 대상 종류 | 예: MEMBERSHIP / HOMEWORK / SUBMISSION_PHOTO / PERFORMANCE_RECORD / EXAM_SCORE / TEACHER_MEMO / COUNSELING_NOTE / STUDENT_EXPORT / REPORT (가칭) | 가칭. 값 목록 확정은 WBS 1.0.24b |
| `permission_change_logs.actor_type` | 행위자 종류 | USER / OPERATOR / SYSTEM | 가칭. 확정은 해당 WBS 설계 때 |
| `permission_change_logs.change_code` | 변경 코드 | 예: ROLE_ADDED / ROLE_REMOVED / ASSIGNMENT_ADDED / ASSIGNMENT_REMOVED / RESPONSIBILITY_TRANSFERRED / MEMBERSHIP_APPROVED / MEMBERSHIP_SUSPENDED / MEMBERSHIP_UNSUSPENDED / AUTH_APPROVAL_APPROVED / AUTH_APPROVAL_REJECTED / ORGANIZATION_CREATED / ORGANIZATION_REGISTRATION_VERIFIED / DIRECTOR_INVITATION_ISSUED / MEMBERSHIP_IN_PERSON_CONFIRMED(선생님 대면 확인, 본인 확인 방법 `IN_PERSON`, v1.1) / MEMBERSHIP_APPROVAL_CANCELED(원장 QR 자동 승인을 [잘못 들어왔어요]로 취소, v1.1). 사건 하나에 코드 하나 | 가칭. 예시 목록, 확정은 해당 WBS 설계 때 |
| `membership_consents.withdrawn_by_membership_id` | 철회를 입력한 원장 | — | 가칭. 말·전화로 받은 철회를 원장이 대신 넣을 때 채웁니다. 철회를 받은 방법은 `withdraw_channel` |
| `membership_consents.invalidated_at` | 무효 표시 시각 | — | 가칭. v1.3. 생년월일 정정 뒤 법정대리인 동의가 들어올 때 이전 본인 동의를 무효로 표시합니다(L-02). 그 전 14일 정지 동안은 동의 상태가 아니라 소속 정지로 모든 처리를 막습니다 |
| `messages.sender_role` | 보낸 쪽 역할 | STUDENT / GUARDIAN / TEACHER / DIRECTOR (가칭) | 가칭. 확정은 WBS 3.2.1 설계 때. 소속이 지워져 `sender_id`가 비어도 남음(법무 L-36). 보낼 때 서버가 채우고 빈 값 없음 |
| `invitations.qr_token_hash` | QR 1회용 코드 해시 | — | 가칭. v1.1. 빈 값 허용. 확정은 해당 WBS 설계 때(11/24 개발) |
| `invitations.qr_issued_at` | QR을 만든 시각 | — | 가칭. v1.1. 빈 값 허용 |
| `invitations.qr_expires_at` | QR 만료 시각 | — | 가칭. v1.1. 빈 값 허용. 만든 뒤 1분 30초 |
| `invitations.qr_issued_by_membership_id` | QR을 보여 준 사람의 소속 | — | 가칭. v1.1. 빈 값 허용. 원장 또는 그 학생의 담당 선생님 |
| `invitations.in_person_confirmed_by_membership_id` | 선생님 [본인 확인함]을 누른 사람의 소속 | — | 가칭. v1.1. 빈 값 허용. 권한 변경 기록 `MEMBERSHIP_IN_PERSON_CONFIRMED`와 짝 |
| `invitations.in_person_confirmed_at` | [본인 확인함]을 누른 시각 | — | 가칭. v1.1. 빈 값 허용 |
| `invitations.qr_auto_approved_at` | 원장 QR 자동 승인 시각 | — | 가칭. v1.1. 빈 값 허용. [잘못 들어왔어요]를 그날 안에만 보여 주는 기준 |
