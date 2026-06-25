<div align="center">

# 🎮 aloa

**로스트아크 AI 챗봇** — RAG로 공략을 답하고, 로스트아크 Open API로 실시간 정보를 가져오는 Agentic 챗봇

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-000000?logo=nextdotjs&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-8E75B2?logo=googlegemini&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker%20Compose-2496ED?logo=docker&logoColor=white)

</div>

## 📺 데모

<!-- TODO: ⌘⇧5 로 5~8초 녹화 → GIF 변환 후 아래 경로에 배치 -->
![aloa 데모](docs/demo.gif)

> 데모 GIF는 준비 중입니다. (`docs/demo.gif`)

---

## 소개

`aloa` (ai + 로아)는 로스트아크 유저를 위한 AI 챗봇입니다.
- **공략 질문**은 사내 지식(공략 문서)을 임베딩해 **RAG**로 답하고,
- **"내 캐릭터 스펙"** 같은 실시간 질문은 **로스트아크 Open API를 함수 호출(Agentic)** 로 가져와 답합니다.

## ✨ 주요 기능

- 🔎 **RAG** — 공략 문서를 Gemini 임베딩 → 코사인 유사도 top-K 검색 → 답변 컨텍스트로 주입
- 🛠️ **Agentic 툴콜** — 캐릭터 스펙 질문 시 Gemini가 로스트아크 Open API를 자동 호출(function calling)
- 💬 **대화 저장** — 로그인 없이 익명 `client_id`로 대화/메시지를 MySQL에 영구 저장, 이전 맥락 반영
- 🐳 **docker-compose** — `mysql + backend + frontend` 한 번에 기동

## 🏗️ 아키텍처

```mermaid
flowchart LR
    U([사용자]) -->|질문| FE[Next.js 챗 UI]
    FE -->|POST /chat| BE[FastAPI]

    BE -->|① 임베딩 + 코사인 검색| RAG[(공략 임베딩<br/>guides.md)]
    BE -->|② 컨텍스트 + 질문| G[Gemini 2.5 Flash]
    G -.->|③ function calling| LA[로스트아크 Open API]
    BE -->|대화/메시지 저장| DB[(MySQL)]

    G -->|답변| BE
    BE -->|answer| FE
```

**흐름**: 질문 → 공략 RAG 검색 → Gemini에 `컨텍스트 + 질문 + 툴` 전달 → (캐릭터 질문이면 로아 API 자동 호출) → 답변 생성 → 대화 MySQL 저장

## 🧰 기술 스택

| 영역 | 사용 |
|---|---|
| Backend | **FastAPI**, SQLAlchemy(ORM), PyMySQL |
| Frontend | **Next.js 15**, React 19 (순수 CSS 디자인) |
| AI | **Google Gemini** (chat: 2.5-flash, embedding: gemini-embedding-001) |
| 외부 연동 | **로스트아크 Open API** (function calling) |
| DB / Infra | **MySQL 8**, **Docker Compose** |

## 📁 구조

```
aloa/
├─ backend/                FastAPI
│  ├─ app/
│  │  ├─ main.py           라우터(/chat, /conversations) + 테이블 생성
│  │  ├─ rag.py            Gemini 임베딩 + 코사인 검색
│  │  ├─ tools.py          로스트아크 Open API 툴
│  │  ├─ llm.py            RAG + 툴콜 → Gemini 답변
│  │  ├─ db.py / models.py SQLAlchemy 엔진 + 엔티티(Conversation/Message)
│  │  └─ data/guides.md    시드 공략
│  └─ requirements.txt
├─ frontend/               Next.js 챗 UI
├─ compose/                Dockerfile (backend / frontend)
└─ docker-compose.yml.sample
```

## 🚀 실행 (docker-compose)

1. `docker-compose.yml.sample` → `docker-compose.yml` 로 복사 후 키 입력
   ```yaml
   - GEMINI_API_KEY=...       # 필수: https://aistudio.google.com/apikey
   - LOSTARK_API_KEY=...      # 선택: https://developer-lostark.game.onstove.com/
   ```
2. 기동
   ```bash
   docker compose up --build
   ```
   - 프론트 http://localhost:3000 · 백엔드 http://localhost:8000

> 로컬 직접 실행은 `backend/.env.example` 참고 (uvicorn + 로컬 MySQL).

## 🗺️ 다음 단계

- [ ] SSE 토큰 스트리밍 (타이핑 효과)
- [ ] 로아 API 툴 추가 (보석/악세 시세, 경매장)
- [ ] 대화 목록 사이드바 UI
- [ ] 공략 데이터 크롤링 + 청킹 고도화
