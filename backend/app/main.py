"""aloa 백엔드 = FastAPI. /chat 으로 로아 RAG+툴콜 챗봇 + 대화 저장(MySQL)."""
import time
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # backend/.env 로드(로컬 직접 실행 시)

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

from . import rag, llm
from .db import Base, engine, get_db
from .models import Conversation, Message


def _wait_db(retries: int = 30, delay: int = 2):
    """MySQL 컨테이너 최초 초기화 레이스 대비 — 연결될 때까지 재시도."""
    for i in range(1, retries + 1):
        try:
            with engine.connect() as c:
                c.execute(text("SELECT 1"))
            print("[aloa] DB 연결 완료")
            return
        except Exception as e:
            print(f"[aloa] DB 대기 {i}/{retries} … ({type(e).__name__})")
            time.sleep(delay)
    raise RuntimeError("DB 연결 실패 — mysql-dev 상태 확인 필요")

app = FastAPI(title="aloa - 로스트아크 AI 챗봇")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatIn(BaseModel):
    message: str
    conversation_id: str | None = None
    client_id: str | None = None


@app.on_event("startup")
def _startup():
    _wait_db()
    # 테이블 자동 생성 (bbftown은 synchronize=false+마이그레이션이지만, 데모는 create_all로 단순화)
    Base.metadata.create_all(bind=engine)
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
def chat(body: ChatIn, db: Session = Depends(get_db)):
    # 1) 대화 thread 확보 (없으면 새로 생성, 제목=첫 메시지)
    if body.conversation_id:
        conv = db.get(Conversation, body.conversation_id)
        if not conv:
            raise HTTPException(404, "conversation not found")
    else:
        conv = Conversation(client_id=body.client_id, title=body.message[:40] or "새 대화")
        db.add(conv)
        db.flush()  # conv.id 확보

    # 2) 이전 대화 맥락 로드
    history = [(m.role, m.content) for m in conv.messages]

    # 3) 사용자 메시지 저장
    db.add(Message(conversation_id=conv.id, role="user", content=body.message))

    # 4) LLM 답변 (RAG + 툴콜 + 이전 맥락) — 실패해도 크래시 대신 메시지로
    try:
        reply = llm.answer(body.message, history=history)
    except Exception as e:
        reply = f"⚠️ 답변 생성 실패: {type(e).__name__} — {e}"

    # 5) 답변 저장
    db.add(Message(conversation_id=conv.id, role="assistant", content=reply))
    db.commit()

    return {"conversation_id": conv.id, "answer": reply}


@app.get("/conversations")
def list_conversations(client_id: str, db: Session = Depends(get_db)):
    rows = (
        db.query(Conversation)
        .filter(Conversation.client_id == client_id)
        .order_by(Conversation.created_at.desc())
        .all()
    )
    return [{"id": c.id, "title": c.title, "created_at": str(c.created_at)} for c in rows]


@app.get("/conversations/{conv_id}")
def get_conversation(conv_id: str, db: Session = Depends(get_db)):
    conv = db.get(Conversation, conv_id)
    if not conv:
        raise HTTPException(404, "conversation not found")
    return {
        "id": conv.id,
        "title": conv.title,
        "messages": [{"role": m.role, "content": m.content} for m in conv.messages],
    }
