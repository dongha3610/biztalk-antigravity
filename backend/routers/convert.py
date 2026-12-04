"""업무 말투 변환 API 라우터."""

from fastapi import APIRouter, HTTPException, status

from models.schemas import ConvertRequest, ConvertResponse
from services.tone_converter import convert_tone

router = APIRouter(tags=["Convert"])


@router.post("/convert", response_model=ConvertResponse)
async def convert_message(request: ConvertRequest) -> ConvertResponse:
    """입력 텍스트를 지정된 수신 대상의 비즈니스 말투로 변환한다."""
    try:
        converted_text = await convert_tone(
            text=request.text,
            target_audience=request.target_audience,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="LLM API 호출 중 오류가 발생했습니다.",
        ) from exc

    return ConvertResponse(
        converted_text=converted_text,
        target_audience=request.target_audience,
        original_text=request.text,
    )
