# AGENTS.md — 업무 말투 변환기 (biztalk_antigravity)

이 문서는 `biztalk_antigravity` 프로젝트를 개발할 때 Antigravity 에이전트가 따라야 할 프로젝트 개요, 아키텍처 기준, 개발 원칙 및 작업 규칙을 정의합니다.

---

## 1. 프로젝트 개요

- **서비스명**: 업무 말투 변환기 (`biztalk_antigravity`)
- **목적**: 사용자가 편하게 입력한 원문을 수신 대상에 맞는 적절한 비즈니스·업무 말투로 자동 변환해주는 웹 서비스 (One Day 프로젝트)
- **수신 대상 코드 (`target_audience`)**:
  - `boss` (상사 / 임원): 격식 있는 경어체, 공손하고 간결하게
  - `colleague` (타팀 동료): 정중하되 협조적인 업무 어조
  - `client` (고객 / 외부): 친절하고 신뢰감을 주는 서비스 어조
  - `team` (팀 내 동료): 간결하고 실무적인 어조
- **핵심 문서**:
  - 기획/요구사항 명세: [PRD_업무말투변환기.md](./PRD_업무말투변환기.md)
  - 프로그램 개요: [개요서_업무말투변환기.md](./개요서_업무말투변환기.md)

---

## 2. 현재 저장소 상태 및 목표 구조

### 현재 저장소 구성
- 문서: `PRD_업무말투변환기.md`, `개요서_업무말투변환기.md`
- 환경/Git: `.env` (API 키 보관, Git 제외), `.gitignore`
- 에이전트 커스터마이징 (`.agents/`):
  - `mcp_config.json`: `github`, `context7`, `playwright` MCP 서버 연결
  - `skills/karpathy-guidelines/SKILL.md`: 코드 작성/리뷰/리팩토링 행동 지침
  - `skills/frontend-design/SKILL.md`: UI 설계 및 스타일링 지침
- 참고: STEP 1(환경 준비) 및 STEP 2(백엔드 구현·검증)가 완료되었으며, STEP 3(프론트엔드 구현)과 STEP 4(Vercel 배포: https://biztalk-antigravity-six.vercel.app/)까지 완료되었습니다. 프론트엔드는 Vercel 배포(Root Directory `backend`)를 위해 `backend/public/`에 있으며, `app.js`는 같은 서버 주소(`API_BASE = ""`)로 API를 호출합니다. 로컬에서는 FastAPI가 `public/`을 서비스하고, Vercel(`VERCEL` 환경 변수)에서는 플랫폼이 서비스합니다.

### 목표 디렉토리 구조 (`PRD_업무말투변환기.md` §6 기준)
```text
biztalk_antigravity/
├── .venv/                      # Python 가상환경
├── backend/
│   ├── main.py                 # FastAPI 앱, CORS, 정적 페이지 라우팅
│   ├── routers/
│   │   └── convert.py          # POST /api/convert 라우터
│   ├── services/
│   │   └── tone_converter.py   # LangChain + Upstage 연동 로직
│   ├── prompts/
│   │   └── templates.py        # 수신 대상별 시스템 프롬프트 템플릿
│   ├── models/
│   │   └── schemas.py          # Pydantic 요청/응답 스키마
│   ├── requirements.txt        # 최신 패키지 버전 명시
│   └── public/                 # 프론트엔드 (Vercel Root=backend에서 CDN으로 서비스)
│       ├── index.html          # 메인 UI
│       ├── css/
│       │   └── style.css       # 스타일시트
│       └── js/
│           └── app.js          # API 호출, 로딩 상태, 복사 기능
├── .env                        # UPSTAGE_API_KEY (절대 커밋 금지)
├── .gitignore
├── PRD_업무말투변환기.md
├── 개요서_업무말투변환기.md
└── AGENTS.md
```

---

## 3. 기술 스택 및 API 기준

| 영역 | 기술 | 비고 |
|------|------|------|
| Frontend | HTML5 / CSS3 / JavaScript (ES6+) | 프레임워크 미사용 (Vanilla JS) |
| Backend | Python 3.11+ / FastAPI / Uvicorn | `uvicorn main:app --reload` |
| AI 연동 | 최신 `langchain` / `langchain-upstage` | `ChatUpstage` 사용 |
| AI 모델 | Upstage Solar-Pro4 | 문서 간 표기 차이(`개요서`의 Solar-Pro3 vs `PRD`의 Solar-Pro4)는 구현 전 최신 공식 문서/모델 ID 확인 필수 |
| 환경 변수 | `python-dotenv` | `.env`의 `UPSTAGE_API_KEY` 로드 |
| 배포 | GitHub / Vercel | 프론트엔드 및 백엔드 배포 |

### 핵심 엔드포인트 (`PRD_업무말투변환기.md` §2, §7)
- `GET /health` → `{ "status": "ok" }`
- `POST /api/convert`
  - 요청: `{ "text": string (1자 이상), "target_audience": "boss" | "colleague" | "client" | "team" }`
  - 응답 (200): `{ "converted_text": string, "target_audience": string, "original_text": string }`
  - 오류 응답: `422` (유효성 검증 실패), `500` (LLM API 호출 오류)
- `GET /docs`: FastAPI Swagger UI 제공
- 정적 페이지 라우팅: FastAPI에서 `index.html` 서빙 지원 + CORS 설정 포함

---

## 4. Antigravity 개발 필수 규칙

### 4-1. 바이브 코딩 3원칙 준수
1. **완료 기준과 범위 엄수 (Scope Guard)**
   - 구현 목표는 `PRD_업무말투변환기.md` §2 체크리스트와 필수 기능(`F-01`~`F-06`: 텍스트 입력, 수신 대상 선택 4종, 말투 변환, 결과 출력, 로딩 표시, 결과 복사)에 한정합니다.
   - 제외 기능(로그인/회원 기능, DB 기반 변환 이력 저장, 과도한 디자인 고도화, 복잡한 에러 재시도 로직)이나 요청받지 않은 기능을 임의로 추가하지 않습니다.
2. **조사 먼저, 구현 나중 (Research First)**
   - `langchain`, `langchain-upstage` (`ChatUpstage`), Upstage 모델명(`solar-pro4` 등 실제 API 모델 ID), FastAPI, Vercel 설정 등 외부 라이브러리·API를 구현하기 전에 반드시 `context7` MCP 또는 공식 문서로 최신 버전과 사용법을 먼저 확인하고 설명한 뒤 코드를 작성합니다.
3. **버그 분석 먼저, 수정 나중 (Root-Cause First)**
   - 오류 발생 시 임의로 코드를 덮어쓰거나 우회하지 말고, 원인 분석과 발생 맥락을 먼저 설명한 뒤 최소한의 범위로 수정합니다.

### 4-2. 코드 품질 및 변경 원칙 (`.agents/skills/karpathy-guidelines` 반영)
- **가정 확인**: 모호한 요구사항이나 문서 간 불일치(예: 모델명 표기 차이, 로컬 개발 시 API Base URL 처리)가 있으면 임의로 결정하지 말고 사용자에게 확인합니다.
- **단순성 유지**: 단일 용도 로직을 과도하게 추상화하거나 불필요한 설정/옵션을 만들지 않습니다.
- **외과적 수정 (Surgical Changes)**: 요청과 직접 관련된 코드·파일만 수정하고, 무관한 기존 문서나 코드를 임의로 리팩토링하거나 포맷팅하지 않습니다.
- **계층 분리 준수**: 라우터(`routers/`), 비즈니스/LLM 로직(`services/`), 프롬프트(`prompts/`), 스키마(`models/`) 책임을 섞지 않습니다.
- **프론트엔드 규칙**: Vanilla HTML/CSS/JS를 유지하며, 별도 UI 고도화 요청이 있는 경우 `.agents/skills/frontend-design/SKILL.md`의 디자인 원칙을 참고합니다.

### 4-3. 보안 및 환경 관리
- **민감 파일 접근/노출 금지**: `.env` 파일의 내용을 읽거나, 터미널/응답에 출력하거나, Git에 커밋하지 않습니다.
- **`.gitignore` 보완**: 현재 `.gitignore`에는 `.env`만 등록되어 있으므로, Python/백엔드 구성 시 `.venv/`, `__pycache__/`, `*.pyc`, `.DS_Store`, `node_modules/` 등이 포함되도록 관리합니다.
- **패키지·가상환경 관리**: `.venv` 가상환경을 사용하고, `backend/requirements.txt`에는 `context7` 등으로 확인한 실제 설치 가능 최신 버전을 명시합니다.
- **Git 작업 주의**: 사용자 확인 없이 자동 커밋(`git commit`)이나 푸시(`git push`)를 수행하지 않습니다.

### 4-4. 검증 및 MCP 도구 활용
- **목표 기반 검증**: 코드 작성 후 반드시 실행 가능한 상태로 검증합니다.
  - 백엔드: `uvicorn main:app` 실행, `GET /health`, `GET /docs`, `POST /api/convert` 정상 응답 및 422/500 예외 동작 확인
  - 프론트엔드: 수신 대상 단일 선택 토글, 변환 요청 및 로딩 표시, 결과 출력, 복사 버튼 동작 확인 (필요 시 `playwright` MCP 활용)
- **MCP 활용**:
  - `context7`: `fastapi`, `langchain`, `langchain-upstage`, `pydantic` 등의 최신 API/버전 조회
  - `playwright`: 브라우저 UI 동작 및 화면 검증
  - `github`: 레포지토리 확인 및 협업 작업 (파괴적·원격 반영 작업은 사전 승인 필수)

### 4-5. 소통 규칙
- 모든 설명, 계획, 보고는 **한국어**로 간결하고 구조화하여 작성합니다.
- 새로운 구현이나 다중 파일 변경 작업 전에는 작업 계획과 영향 범위를 먼저 공유하고 확인받습니다.

---

## 5. 보안 및 금지 사항 (Security & Restrictions)

- **API 키 보호**: `.env` 파일에 저장된 `UPSTAGE_API_KEY` 등이 코드에 노출되거나 커밋되지 않도록 주의합니다.
- **Git 조작**: `~/.gemini/AGENTS.md`에 명시된 Git 관련 금지 작업(강제 푸시, 히스토리 파괴 등)을 절대 수행하지 않습니다.
- **응답 언어**: 모든 설명과 주석은 **한국어**로 작성합니다.

---

## 6. `PRD_업무말투변환기.md` 및 `AGENTS.md` 문서 최신화 규칙

- 모든 변경사항이 발생하면(예: 기능·요구사항 변경, 화면 명세 변경, 소스 코드 변경, 라이브러리 버전 변경 등) 관련된 Markdown 문서([PRD_업무말투변환기.md](./PRD_업무말투변환기.md), `AGENTS.md` 등)도 반드시 함께 업데이트합니다.
- 구현이 완료된 사항은 [PRD_업무말투변환기.md](./PRD_업무말투변환기.md)의 `2. 완료 체크리스트`에 모두 체크 표시(`[x]`)하여 완료 여부를 반드시 기록합니다.
- [PRD_업무말투변환기.md](./PRD_업무말투변환기.md)의 `8. 단계별 구현 순서`에서도 단계별 구현이 완료되면 체크 표시(`[x]`)하여 완료 여부를 반드시 기록합니다.


