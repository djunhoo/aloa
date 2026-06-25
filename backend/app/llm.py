"""챗 로직 = RAG 컨텍스트 + 로아 API 툴콜(자동 function calling) → Gemini 답변."""
import os
from google import genai
from google.genai import types

from . import rag
from .tools import get_character_info

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    return _client

SYSTEM = (
    "너는 '로스트아크' 게임 도우미 챗봇이다. 한국어로 친근하게 답한다. "
    "아래 [참고자료]를 우선 활용하고, 특정 캐릭터의 스펙을 물으면 get_character_info 도구를 사용한다. "
    "참고자료에 없고 도구로도 못 구하는 내용은 모른다고 솔직히 말한다."
)


def answer(question: str, history: list[tuple[str, str]] | None = None) -> str:
    contexts = rag.search(question, k=3)
    ctx_text = "\n\n".join(contexts) if contexts else "(관련 자료 없음)"

    hist_text = ""
    if history:
        lines = [f"{'사용자' if r == 'user' else 'aloa'}: {c}" for r, c in history[-6:]]
        hist_text = "[이전 대화]\n" + "\n".join(lines) + "\n\n"

    prompt = f"[참고자료]\n{ctx_text}\n\n{hist_text}[질문]\n{question}"

    resp = _get_client().models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            tools=[get_character_info],   # 자동 function calling
            temperature=0.4,
        ),
    )
    return (resp.text or "").strip() or "답변을 생성하지 못했어요."
