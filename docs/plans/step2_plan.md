# STEP 2. 백엔드 구현 계획

## 1. 사전 조사 결과 (`context7` 및 `.venv` 패키지 확인)

### Upstage Solar-Pro4 및 `langchain-upstage` 조사
- **공식 모델 ID 확인**:
  - Upstage 공식 문서(`console.upstage.ai/docs/models/history`) 기준 `solar-pro3-260126`는 2026-04-30부로 deprecated되었으며, 최신 공식 모델 alias는 소문자 **`solar-pro4`** (`solar-pro4-260806`)임.
  - `PRD_업무말투변환기.md` §8 314행의 `"solar-Pro4"` 표기는 대소문자 오타 가능성이 있어 공식 모델 ID인 `"solar-pro4"` 사용이 필요함.
- **`ChatUpstage` (`langchain-upstage==0.7.7`) 확인**:
  - `.venv` 내 `ChatUpstage` 기본 `model` 값이 `'solar-mini'`이므로, 생성 시 반드시 `ChatUpstage(model="solar-pro4")`를 명시해야 함.
  - `.env`의 `UPSTAGE_API_KEY`를 `python-dotenv`로 로드하면 `ChatUpstage`가 자동으로 인증 키를 인식함.
  - `ChatPromptTemplate.from_messages([("system", system_prompt), ("human", "{text}")])` 파이프라인(`prompt | llm`)과 `ainvoke({"text": text})`를 사용하면 사용자 원문에 중괄호(`{}`)가 포함돼도 안전하게 처리됨.

### FastAPI (`0.165.0`) 정적 페이지 및 API 구성 조사
- `app.frontend("/", directory=...)` 메서드가 내장되어 있어, 일반 API 라우트(`/health`, `/api/*`, `/docs`) 우선순위를 해치지 않으면서 `frontend/` 정적 파일 및 `index.html` 라우팅을 깔끔하게 연결할 수 있음.
- `CORSMiddleware`로 프론트엔드(로컬 Live Server, 파일 열기, Vercel 등)에서 `/api/convert` 호출을 허용함.

---

## 2. 구현 계획 및 영향 범위

### 신규 작성 파일 (구현 순서 준수)
1. `backend/models/schemas.py`
   - `TargetAudience = Literal["boss", "colleague", "client", "team"]`
   - `ConvertRequest`: `text: str = Field(..., min_length=1)` (공백만 있는 문자열도 검증해 422 반환), `target_audience: TargetAudience`
   - `ConvertResponse`: `converted_text: str`, `target_audience: TargetAudience`, `original_text: str`
2. `backend/prompts/templates.py`
   - `PROMPTS: dict[str, str]`: `boss`, `colleague`, `client`, `team` 4종 수신 대상별 시스템 프롬프트 템플릿 정의
   - 한국어 비즈니스 말투 변환 결과 본문만 자연스럽게 출력하도록 지침 포함
3. `backend/services/tone_converter.py`
   - 루트 `.env` 명시 로드 (`load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")`)
   - `ChatUpstage(model="solar-pro4")` + `ChatPromptTemplate` 체인을 통해 비동기 변환 함수 `convert_tone(text, target_audience)` 구현
4. `backend/routers/convert.py`
   - `APIRouter`에 `POST /convert` (`main.py`에서 `prefix="/api"`로 마운트 → `POST /api/convert`) 구현
   - 서비스 호출 실패 시 `HTTPException(status_code=500, detail="LLM API 호출 중 오류가 발생했습니다.")` 반환
5. `backend/main.py`
   - `FastAPI` 앱 생성 (제목/설명 설정으로 `/docs` Swagger UI 제공)
   - `CORSMiddleware` 설정 (`allow_origins=["*"]`, `allow_methods=["*"]`, `allow_headers=["*"]`)
   - `GET /health` → `{"status": "ok"}`
   - `app.include_router(convert.router, prefix="/api")`
   - `app.frontend("/", directory=str(FRONTEND_DIR))`로 정적 페이지(`index.html`) 라우팅 연결

### 문서 최신화 대상 (구현·검증 완료 후)
- `PRD_업무말투변환기.md`: `2. 완료 체크리스트`(백엔드 항목) 및 `8. 단계별 구현 순서`의 `STEP 2. 백엔드 구현` `[x]` 업데이트
- `AGENTS.md`: 백엔드 구현 완료 상태 반영

---

## 3. 검증 계획
1. `cd backend` 후 `uvicorn main:app --port 8000` 로컬 서버 기동 확인
2. `GET /health` → `200 OK` (`{"status": "ok"}`) 확인
3. `GET /docs` → `200 OK` (Swagger UI) 확인
4. `POST /api/convert` 유효성 검증 실패 케이스(`text: ""`, 잘못된 `target_audience`) → `422` 확인
5. `POST /api/convert` 정상 요청 4종(`boss`, `colleague`, `client`, `team`) 실제 Upstage Solar-Pro4 API 호출 테스트 → `200 OK` 확인
6. API 키 오류/모의 실패 시 `500` 오류 응답 형식 확인

---

## 4. 사전 확인 요청 사항

1. **모델 ID 확정**: 문서 간 표기 차이(`개요서`: Solar-Pro3, `PRD`: `"solar-Pro4"`)에 대해 Upstage 공식 모델 ID인 소문자 **`"solar-pro4"`** 로 구현해도 될까요?
2. **외부 API 호출 테스트 승인**: 검증 단계에서 `.env`의 `UPSTAGE_API_KEY`를 사용해 Upstage Solar-Pro4 API를 실제 호출(`POST /api/convert`)해 동작을 확인해도 될까요?
