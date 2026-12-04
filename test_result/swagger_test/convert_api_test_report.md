# POST /api/convert API 자동 테스트 결과 보고서

## 1. 테스트 개요

- **테스트 일시**: 2026-12-04 17:33 ~ 17:42 (KST)
- **테스트 대상**: `http://localhost:8000/docs` (`POST /api/convert`)
- **테스트 방법**: Playwright MCP를 이용한 Swagger UI(`Try it out` → `Execute`) 자동화 테스트
- **요청 스키마 기준**: `backend/models/schemas.py` (`text`, `target_audience`: `boss` | `colleague` | `client` | `team`)
- **공통 입력 원문 (`original_text`)**:
  > 오늘 회의 시간 3시로 바뀐 거 맞지? 자료 좀 미리 보내줄 수 있어?

---

## 2. 테스트 결과 요약

| No | `target_audience` | 수신 대상 | HTTP 상태 | 결과 | `content-length` | 스크린샷 |
| :-: | :--- | :--- | :-: | :-: | :-: | :--- |
| 1 | `boss` | 상사 / 임원 | 200 | PASS | 327 | [convert_boss_result](./convert_boss_result-2026-12-04T08-36-22-308Z.png) |
| 2 | `colleague` | 타팀 동료 | 200 | PASS | 440 | [convert_colleague_result](./convert_colleague_result-2026-12-04T08-39-55-607Z.png) |
| 3 | `client` | 고객 / 외부 | 200 | PASS | 316 | [convert_client_result](./convert_client_result-2026-12-04T08-40-42-474Z.png) |
| 4 | `team` | 팀 내 동료 | 200 | PASS | 314 | [convert_team_result](./convert_team_result-2026-12-04T08-42-35-469Z.png) |

- **총 4건 중 4건 성공 (성공률 100%)**

---

## 3. 수신 대상별 상세 테스트 결과

### 3.1 `boss` (상사 / 임원)

- **요청 본문**
  ```json
  {
    "text": "오늘 회의 시간 3시로 바뀐 거 맞지? 자료 좀 미리 보내줄 수 있어?",
    "target_audience": "boss"
  }
  ```
- **응답 본문 (`200 OK`)**
  ```json
  {
    "converted_text": "오늘 회의 시간이 오후 3시로 변경된 것이 맞는지 확인 부탁드립니다. 가능하다면 회의 자료도 미리 공유해 주시면 감사하겠습니다.",
    "target_audience": "boss",
    "original_text": "오늘 회의 시간 3시로 바뀐 거 맞지? 자료 좀 미리 보내줄 수 있어?"
  }
  ```
- **어조 확인**: 격식 있는 경어체를 사용하며, 요청 사항을 공손하게("가능하다면 ... 감사하겠습니다") 전달함.

### 3.2 `colleague` (타팀 동료)

- **요청 본문**
  ```json
  {
    "text": "오늘 회의 시간 3시로 바뀐 거 맞지? 자료 좀 미리 보내줄 수 있어?",
    "target_audience": "colleague"
  }
  ```
- **응답 본문 (`200 OK`)**
  ```json
  {
    "converted_text": "안녕하세요. 오늘 회의 시간이 3시로 변경된 것으로 확인했는데, 맞을까요? 만약 변경이 맞다면, 회의 전 미리 검토할 수 있도록 관련 자료를 미리 공유해 주실 수 있을까요? 확인 후 회신 부탁드립니다. 감사합니다.",
    "target_audience": "colleague",
    "original_text": "오늘 회의 시간 3시로 바뀐 거 맞지? 자료 좀 미리 보내줄 수 있어?"
  }
  ```
- **어조 확인**: 인사말과 마무리 인사를 포함해 정중하고 협조적인 업무 어조로 변환됨.

### 3.3 `client` (고객 / 외부)

- **요청 본문**
  ```json
  {
    "text": "오늘 회의 시간 3시로 바뀐 거 맞지? 자료 좀 미리 보내줄 수 있어?",
    "target_audience": "client"
  }
  ```
- **응답 본문 (`200 OK`)**
  ```json
  {
    "converted_text": "오늘 회의 시간이 3시로 변경된 것이 맞는지 확인 부탁드립니다. 아울러 회의 자료를 미리 공유해 주시면 감사하겠습니다.",
    "target_audience": "client",
    "original_text": "오늘 회의 시간 3시로 바뀐 거 맞지? 자료 좀 미리 보내줄 수 있어?"
  }
  ```
- **어조 확인**: 정중하고 신뢰감을 주는 격식체("아울러 ... 공유해 주시면 감사하겠습니다")로 변환됨.

### 3.4 `team` (팀 내 동료)

- **요청 본문**
  ```json
  {
    "text": "오늘 회의 시간 3시로 바뀐 거 맞지? 자료 좀 미리 보내줄 수 있어?",
    "target_audience": "team"
  }
  ```
- **응답 본문 (`200 OK`)**
  ```json
  {
    "converted_text": "오늘 회의 시간이 3시로 변경된 것이 맞는지 확인 부탁드립니다. 회의 자료는 사전에 공유해 주시면 미리 검토하겠습니다.",
    "target_audience": "team",
    "original_text": "오늘 회의 시간 3시로 바뀐 거 맞지? 자료 좀 미리 보내줄 수 있어?"
  }
  ```
- **어조 확인**: 불필요한 수식을 줄이고 간결하고 실무적인 어조로 변환됨.

---

## 4. 종합 의견

- 4가지 `target_audience`(`boss`, `colleague`, `client`, `team`) 모두 `POST /api/convert` 엔드포인트에서 `200 OK` 및 스키마(`ConvertResponse`)에 맞는 JSON 응답을 정상 반환함을 확인했습니다.
- 동일한 원문 입력에 대해 수신 대상별 성격에 맞는 어조 차이가 반영되었으며, `original_text` 및 `target_audience` 필드도 요청 값과 일치하게 반환되었습니다.
