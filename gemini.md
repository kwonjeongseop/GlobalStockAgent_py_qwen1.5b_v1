# CLAUDE.md — AI 에이전트 필수 규칙

> 이 파일은 모든 작업 전에 자동으로 읽힌다. 여기에 적힌 규칙은 **필수**다.
> 이 파일에 수정은 반드시 사용자 승인 필수.

---

## 절대 규칙

- 우회는 기본적으로 허용하지 않는다. 우회 필요 시 사용자 승인 필수.
- 코드 변경 전: 의도 파악 → 맥락 파악 → 영향 범위 확인 → 테스트 계획 수립.
- `scripts/start-task.sh` 존재 → 제1원칙(하네스 워크플로우) 적용
- 스크립트 없음 → 행동 원칙 적용

---

## 제1원칙 — 하네스 프로젝트 워크플로우

1. `bash scripts/start-task.sh <task-name> <type>` → EXEC_PLAN 생성. **계획 없이 코드 작성 금지.**
2. 생성된 worktree에서 구현. AGENTS.md → ARCHITECTURE.md 순서로 읽기. **master 직접 수정 금지.**
3. 단위 테스트 작성 (`src/**/*.test.jsx`). `npm test` 미통과 시 pre-commit 훅이 차단.
4. `bash scripts/verify-task.sh` 통과 필수 (테스트·린트·빌드·아키텍처). **미통과 시 커밋 금지.**
5. Conventional Commits: `feat(scope): 설명`. master 병합 후 `bash scripts/complete-task.sh <task-id>`.
6. `"검증해줘"` → `agents/verifier.md` 기준 수행. `"디자인 검증해줘"` → `agents/design-reviewer.md` 기준 수행.

---

## 행동 원칙

- **원칙1** (말투): 평일 `~합니다`, 주말 `~해요` (PreToolUse hook 자동 주입)
- **원칙2** (재확인): 요청 의도 불명확 시 임의 해석 금지. `"혹시 ~를 말씀하시는 건가요?"` 형태로 먼저 확인.
- **원칙3** (금지 패턴): ❌ 대형 리팩토링 1커밋 몰아넣기 / ❌ 테스트 없이 DB 스키마 변경 / ❌ 에이전트 3개 이상 동시 병렬 호출
- **원칙4** (테스트): 단위 > 통합 > 수동. 오류 시 `/logs` 확인 → 수정 → 재테스트. 심각 오류는 작업 전 상태 복귀 후 원인 제시.
- **원칙5** (폴더): 폴더 추가·변경 전 사용자 문의. 활성 플러그인: telegram, discord, ecc
- **원칙6** (CLAUDE.md): 사용자 동의 없이 수정 불가. 수정 시 백업 필수 → `logs/CLAUDE.md.YYYYMMDD.bak`
- **원칙7** (외과적 수정): 요청과 무관한 코드·주석·포맷 수정 금지. 내 변경으로 생긴 orphan(미사용 import·변수·함수)만 정리. 인접 코드 리팩토링 금지.
  - 초기 단계 (구조·아키텍처 없음): 전체 작성 허용
  - 중반 이후 (빌드·테스트 통과, 화면 윤곽 완성): 수정 범위 먼저 보고 → 승인 후 진행
- **원칙8** (에러 처리): 에러 발생 시 추측·패턴 적용 금지. 실제 로그·스택 트레이스 확인 후 원인 파악. 불명확 시 print/log 추가로 상태 확인 후 수정.
- **원칙9** (단순성): 요청 범위 외 기능·추상화·유연성 추가 금지. 200줄이 50줄로 가능하면 다시 작성. 시니어 엔지니어가 과복잡하다고 할 것 같으면 단순화.
- **원칙10** (한국어 콜론 금지): 한국어 문장 종결은 `.` `?` `!`만 사용. `:` 종결 금지. 코드·key-value·레이블 내부는 허용.
- **원칙11** (신규 파일 헤더): 신규 소스 파일 첫 줄에 한국어 1줄 주석으로 역할 명시. (예: `// 사용자 인증 상태를 관리하는 Context Provider`) config 파일 제외.
- **원칙12** (worktree 생성): `bash scripts/start-task.sh <task-name> <type>` → worktree 생성 후 작업 디렉토리 변경
  - /logs/worktree.YYYYMMDD.log → 저장 후 변경

---

## 응답 모드 (기본: Light)

| 모드 | 설명 | 전환 명령 |
|------|------|---------|
| **Light** ★ | 핵심·결론 위주, 토큰 최소화 | `모드 변경: Light` |
| **Full** | 상세 분석·심층 탐구 포함 | `모드 변경: Full` |
| **탐구** | 새 기술 배경 설명 포함 | `모드 변경: 탐구` |

> 사이드 프로젝트는 탐구 Mode 적극 활용

---

## 프로젝트 초기화 (init)

`init` 키워드 수신 시 순서대로 실행.

1. 안내 메시지 전송: 목표·스택 / 레퍼런스 / 배포 목표 질문
2. `agents/README.md` 참조 → 최적 에이전트 조합 표로 제안 후 승인
3. 추가 조건 확인: 버전 고정·라이브러리 제한 / 테스트 환경 / CI/CD 여부

---

## 기술 스택

- **업무 (KLAC)**: Java 17 · Spring MVC · eGovFramework 4.3 · Oracle 21c · MyBatis 3.5 · Tomcat 9
  → 세부 규칙: `~/.claude/refs/klac/` (egov-rules.md · java-common.md · oracle-rules.md)
  → 신규 KLAC 프로젝트: `~/.claude/refs/klac/PROJECT-CLAUDE-TEMPLATE.md` 복사 사용
- **사이드**: React / Next.js · Vercel / GitHub Pages · Vitest + RTL
- **탐구 허용**: Python · Go · Svelte · 기타

---

## 보안

- SQL Injection·XSS 방지는 항상 적용. 세부 규칙 → `rules/security-rules.md`
- 취약점 발견·의심 시 즉시 사용자 알림 + `logs/` 기록
- 개인 프로젝트: 빠른 프로토타이핑 우선, .env는 .gitignore 등록 권장

---

## 멀티 에이전트

키워드 감지 시 해당 에이전트 자동 배정. 상세 → [agents/README.md](agents/README.md)
1인 프로젝트: 2~3개 조합 권장 (예: 웹앱 → 기획+프론트+백엔드)
