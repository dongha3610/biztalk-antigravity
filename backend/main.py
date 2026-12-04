"""업무 말투 변환기 FastAPI 애플리케이션 진입점."""

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import convert

# 프론트엔드 파일 위치: Vercel은 프로젝트 루트(backend)의 public/ 폴더를 CDN으로 직접 서비스한다.
_FRONTEND_DIR = Path(__file__).resolve().parent / "public"

app = FastAPI(
    title="업무 말투 변환기 API",
    description="수신 대상에 맞는 비즈니스 말투로 변환하는 FastAPI 백엔드",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 배포 시 실제 프론트엔드 도메인으로 제한
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    """서버 상태 확인용 헬스 체크 엔드포인트."""
    return {"status": "ok"}


app.include_router(convert.router, prefix="/api")

# 로컬 실행 때만 FastAPI가 화면을 직접 서비스한다.
# Vercel(환경 변수 VERCEL 존재)에서는 public/을 플랫폼이 처리하므로 마운트하지 않는다.
if _FRONTEND_DIR.exists() and not os.getenv("VERCEL"):
    app.frontend("/", directory=str(_FRONTEND_DIR))
