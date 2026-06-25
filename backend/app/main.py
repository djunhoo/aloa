"""aloa 백엔드 = FastAPI. /chat 으로 로아 RAG+툴콜 챗봇."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # backend/.env 로드

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from . import rag
from . import llm

app = FastAPI(title="aloa - 로스트아크 AI 챗봇")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatIn(BaseModel):
    message: str


@app.on_event("startup")
def _startup():
    md = Path(__file__).resolve().parent.parent / "data" / "guides.md"
    try:
        n = rag.load(str(md))
        print(f"[aloa] 공략 청크 {n}개 임베딩 적재 완료")
    except Exception as e:
        print(f"[aloa] ⚠️ 임베딩 적재 실패(키 확인 필요): {e}")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/chat")
def chat(body: ChatIn):
    return {"answer": llm.answer(body.message)}
