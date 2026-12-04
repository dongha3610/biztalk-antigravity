"""LangChain + Upstage Solar-Pro4 기반 업무 말투 변환 서비스."""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_upstage import ChatUpstage

from prompts.templates import PROMPTS

_ENV_PATH = Path(__file__).resolve().parent.parent.parent / ".env"
_MODEL_NAME = "solar-pro4"

_PROMPT_TEMPLATE = ChatPromptTemplate.from_messages(
    [
        ("system", "{system_prompt}"),
        ("human", "{text}"),
    ]
)


def _create_llm() -> ChatUpstage:
    """루트 .env를 로드한 뒤 Solar-Pro4 ChatUpstage 인스턴스를 생성한다."""
    load_dotenv(dotenv_path=_ENV_PATH)
    if not os.getenv("UPSTAGE_API_KEY"):
        raise ValueError("UPSTAGE_API_KEY 환경 변수가 설정되지 않았습니다.")
    return ChatUpstage(model=_MODEL_NAME)


async def convert_tone(text: str, target_audience: str) -> str:
    """원문 텍스트를 지정된 수신 대상에 맞는 업무 말투로 변환한다."""
    system_prompt = PROMPTS.get(target_audience)
    if system_prompt is None:
        raise ValueError(f"지원하지 않는 수신 대상입니다: {target_audience}")

    chain = _PROMPT_TEMPLATE | _create_llm()
    response = await chain.ainvoke(
        {
            "system_prompt": system_prompt,
            "text": text,
        }
    )
    return str(response.content).strip()
