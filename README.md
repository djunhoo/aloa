# aloa 🎮 — 로스트아크 AI 챗봇 (ai + 로아)

LLM 챗 + RAG + 외부 API 툴콜을 **FastAPI + Next.js**로 구현한 로스트아크 AI 챗봇 프로젝트.

- **RAG**: 로아 공략(`backend/data/guides.md`)을 Gemini 임베딩 → 코사인 검색 → 답변 컨텍스트로 주입
- **Agentic(툴콜)**: "캐릭터 스펙" 질문 시 Gemini가 로스트아크 Open API를 자동 호출(function calling)
- **LLM**: Google Gemini (무료 API)

## 구조
```
aloa/
├─ backend/  (FastAPI)
│  ├─ app/main.py   # FastAPI + /chat
│  ├─ app/rag.py    # 임베딩 + 코사인 검색
│  ├─ app/tools.py  # 로아 Open API 툴
│  ├─ app/llm.py    # RAG + 툴콜 → Gemini 답변
│  ├─ data/guides.md
│  └─ test.html     # Next.js 없이 빠른 테스트용
└─ frontend/ (Next.js) — 챗 UI
```

## 실행 (A) docker-compose — 권장
1. `docker-compose.yml` 의 backend `environment` 에 키를 직접 입력
   - `GEMINI_API_KEY=...` (필수), `LOSTARK_API_KEY=...` (선택)
2. 실행:
```bash
cd aloa
docker compose up --build
```
- 프론트: http://localhost:3000 · 백엔드: http://localhost:8000
- 코드 수정 시 hot-reload(백엔드 uvicorn / 프론트 next dev)

---

## 실행 (B) 로컬 직접 실행

### 1) 백엔드
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # GEMINI_API_KEY 채우기 (로아 키는 선택)
uvicorn app.main:app --reload --port 8000
```
- Gemini 키 발급(무료): https://aistudio.google.com/apikey
- 로아 키 발급(선택, 캐릭터 조회용): https://developer-lostark.game.onstove.com/

### 2) 빠른 테스트 (프론트 없이)
`backend/test.html` 를 브라우저로 열기 → 바로 질문

### 3) 프론트엔드 (Next.js)
```bash
cd frontend
npm install
npm run dev      # http://localhost:3000
```

## 다음 단계 (MVP3+)
- SSE 토큰 스트리밍 (타이핑 효과)
- 로아 API 툴 추가 (보석/악세 시세, 경매장)
- 공략 데이터 크롤링 + 청킹 고도화
- 대화 히스토리 저장 / 사용량 기록
