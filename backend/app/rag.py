"""RAG: 공략 md를 문단 단위로 쪼개 Gemini 임베딩 → 코사인 유사도 검색.
   (임베딩 저장 + brute-force 코사인 top-K 방식)"""
import os, re
import numpy as np
from google import genai

EMBED_MODEL = os.environ.get("EMBED_MODEL", "gemini-embedding-001")

_chunks: list[str] = []
_matrix: np.ndarray | None = None  # (N, dim), L2 정규화됨
_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    return _client


def _embed(texts: list[str]) -> np.ndarray:
    res = _get_client().models.embed_content(model=EMBED_MODEL, contents=texts)
    vecs = np.array([e.values for e in res.embeddings], dtype=np.float32)
    # L2 정규화 → 내적 = 코사인 유사도
    norms = np.linalg.norm(vecs, axis=1, keepdims=True)
    return vecs / np.clip(norms, 1e-8, None)


def load(md_path: str) -> int:
    """md를 '## 헤딩' 단위 청크로 쪼개 임베딩 적재."""
    global _chunks, _matrix
    text = open(md_path, encoding="utf-8").read()
    parts = re.split(r"\n(?=## )", text)
    _chunks = [p.strip() for p in parts if p.strip() and not p.strip().startswith("# 로스트아크")]
    _matrix = _embed(_chunks)
    return len(_chunks)


def search(query: str, k: int = 3) -> list[str]:
    if _matrix is None or not _chunks:
        return []
    q = _embed([query])[0]
    sims = _matrix @ q                       # 코사인 유사도 벡터
    idx = np.argsort(sims)[::-1][:k]         # top-K
    return [_chunks[i] for i in idx]
