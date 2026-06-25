"use client";
import { useState, useRef, useEffect } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";
const SUGGESTIONS = [
  "발탄 2관문 기믹 알려줘",
  "각인 어떻게 맞춰?",
  "보석 세팅 추천해줘",
  "캐릭터 '아무개' 스펙 봐줘",
];

type Msg = { role: "user" | "assistant"; text: string };

export default function Home() {
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [convId, setConvId] = useState<string | null>(null);
  const clientId = useRef<string>("");
  const endRef = useRef<HTMLDivElement>(null);

  // 로그인 없이 브라우저별 식별 — localStorage에 익명 client_id 저장
  useEffect(() => {
    let cid = localStorage.getItem("aloa_client_id");
    if (!cid) {
      cid = crypto.randomUUID();
      localStorage.setItem("aloa_client_id", cid);
    }
    clientId.current = cid;
  }, []);

  useEffect(() => endRef.current?.scrollIntoView({ behavior: "smooth" }), [msgs, loading]);

  async function ask(message: string) {
    if (!message.trim() || loading) return;
    setInput("");
    setMsgs((m) => [...m, { role: "user", text: message }]);
    setLoading(true);
    try {
      const r = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message,
          conversation_id: convId,
          client_id: clientId.current,
        }),
      });
      const d = await r.json();
      if (d.conversation_id) setConvId(d.conversation_id);
      setMsgs((m) => [...m, { role: "assistant", text: d.answer ?? "(응답 없음)" }]);
    } catch (err) {
      setMsgs((m) => [...m, { role: "assistant", text: "⚠️ 오류: " + err }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div className="logo">🎮</div>
        <div>
          <div className="title">aloa</div>
          <div className="subtitle">로스트아크 AI 챗봇 · RAG + Open API</div>
        </div>
      </header>

      <div className="chat">
        {msgs.length === 0 && !loading && (
          <div className="empty">
            로스트아크에 대해 무엇이든 물어보세요 🏝️
            <br />
            공략은 RAG로, 캐릭터 스펙은 로아 API로 답해드려요.
          </div>
        )}
        {msgs.map((m, i) => (
          <div key={i} className={`row ${m.role === "user" ? "user" : "bot"}`}>
            <div>
              <div className="who">{m.role === "user" ? "나" : "aloa"}</div>
              <div className="bubble">{m.text}</div>
            </div>
          </div>
        ))}
        {loading && (
          <div className="row bot">
            <div>
              <div className="who">aloa</div>
              <div className="bubble typing"><span /><span /><span /></div>
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      {msgs.length === 0 && (
        <div className="chips">
          {SUGGESTIONS.map((s) => (
            <div key={s} className="chip" onClick={() => ask(s)}>{s}</div>
          ))}
        </div>
      )}

      <form className="composer" onSubmit={(e) => { e.preventDefault(); ask(input); }}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="메시지를 입력하세요…"
        />
        <button disabled={loading}>전송</button>
      </form>
    </div>
  );
}
