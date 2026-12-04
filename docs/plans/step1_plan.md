# STEP 1. 환경 준비 구현 계획

## 1. 사전 조사 결과 (`context7` 및 현재 환경 확인)

### 현재 저장소 점검
- **Python 버전**: `Python 3.12.10` (PRD 기준 3.11+ 충족)
- **Git 원격 저장소**: `origin https://github.com/dongha3610/biztalk-antigravity.git` (이미 연결됨)
- **`.env` 파일**: 루트 디렉토리에 이미 존재함 (보안 원칙에 따라 내용 조회/수정 없음)
- **`.gitignore` 파일**: 현재 `.env` 1줄만 등록됨

### `context7` / 공식 문서 기반 의존성 조사
1. **FastAPI & Uvicorn**
   - FastAPI `0.112.0` 이후부터 `uvicorn` 등 표준 의존성 포함 시 `fastapi[standard]` 설치를 권장함 (`pip install "fastapi[standard]"`).
   - `uvicorn[standard]`를 함께 명시하거나 `fastapi[standard]`로 ASGI 서버 구성을 확보함.
2. **LangChain & Upstage (`langchain-upstage`)**
   - `langchain-upstage` 패키지(`pip install -U langchain-upstage`)가 `ChatUpstage` 클래스를 제공함.
   - Upstage 공식 문서(`console.upstage.ai`) 기준 최신 기본 모델 ID로 `solar-pro4` 사용 확인.
3. **환경 변수 (`python-dotenv`)**
   - `pip install python-dotenv`로 `.env` 파일의 `UPSTAGE_API_KEY` 로드 지원.

---

## 2. 작업 계획 및 영향 범위

### 영향받는 파일 및 디렉토리
- **신규 디렉토리**:
  - `backend/` (`routers/`, `services/`, `prompts/`, `models/`)
  - `frontend/` (`css/`, `js/`)
  - `.venv/` (Python 가상환경)
- **수정 파일**:
  - `.gitignore`: `.env` 유지 + `.venv/`, `__pycache__/`, `*.pyc`, `.DS_Store`, `node_modules/` 등 추가
  - `PRD_업무말투변환기.md`: STEP 1 완료 후 `8. 단계별 구현 순서`의 `STEP 1` 및 `2. 완료 체크리스트`의 `.env`/`.gitignore` 항목 `[x]` 업데이트
- **신규 파일**:
  - `backend/requirements.txt`: `fastapi[standard]`, `uvicorn[standard]`, `langchain`, `langchain-upstage`, `python-dotenv` 최신 호환 버전 명시 (가상환경 설치 후 실제 설치된 호환 버전 검증)
  - `backend/routers/__init__.py`, `backend/services/__init__.py`, `backend/prompts/__init__.py`, `backend/models/__init__.py` (Python 패키지 인식 및 디렉토리 구조 유지용 빈 파일, 필요 시)

### 실행 단계
1. 디렉토리 구조 생성 (`backend/...`, `frontend/...`)
2. `.gitignore` 보완
3. `backend/requirements.txt` 작성 (조사된 최신 버전 기준)
4. `.venv` 가상환경 생성 (`python -m venv .venv`)
5. `.venv` 내에 `backend/requirements.txt` 패키지 설치 (`pip install -r backend/requirements.txt`)
6. 설치 검증 (`pip list` 및 주요 패키지 import 확인)
7. `PRD_업무말투변환기.md`의 STEP 1 체크박스 업데이트

---

## 3. 확인 요청 사항

1. `backend/requirements.txt`의 버전 표기 방식은 **최신 호환 버전 기준(`>=`로 작성 후 설치 검증)** 과 **설치 직후 정확한 버전 고정(`==`)** 중 어떤 방식을 원하시나요? (별도 지정이 없으면 `>=`로 작성 후 설치 검증된 버전을 기록합니다.)
2. 아래 패키지 설치 작업 실행에 대한 승인이 필요합니다.
