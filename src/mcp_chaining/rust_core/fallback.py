"""Pure-Python 1:1 fallback implementations for mcp_chaining.rust_core."""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict, deque
from typing import Any

_WORD_RE = re.compile(r"[a-zA-Z0-9_]+")


def bfs_shortest_path_py(
    edges: list[tuple[str, str]],
    start: str,
    target: str,
) -> list[str]:
    """Pure-Python BFS shortest path on directed edges."""
    if start == target:
        return [start]
    adj: dict[str, list[str]] = defaultdict(list)
    for u, v in edges:
        adj[u].append(v)
    visited: set[str] = {start}
    parent: dict[str, str] = {}
    queue: deque[str] = deque([start])
    while queue:
        cur = queue.popleft()
        for nxt in adj.get(cur, ()):
            if nxt not in visited:
                visited.add(nxt)
                parent[nxt] = cur
                if nxt == target:
                    path = [target]
                    p = target
                    while p in parent:
                        prev = parent[p]
                        path.append(prev)
                        if prev == start:
                            break
                        p = prev
                    path.reverse()
                    return path
                queue.append(nxt)
    return []


def _trigrams(text: str) -> set[str]:
    low = text.lower()
    if len(low) < 3:
        return {low} if low else set()
    return {low[i : i + 3] for i in range(len(low) - 2)}


def rank_tools_py(
    query: str,
    docs: list[dict[str, str]],
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """Pure-Python BM25 + character-trigram Jaccard tool ranker."""
    if not docs or top_k <= 0:
        return []
    q_toks = {t.lower() for t in _WORD_RE.findall(query)}
    q_tri = _trigrams(query)
    doc_toks = [[t.lower() for t in _WORD_RE.findall(d.get("text", ""))] for d in docs]
    n_docs = len(docs)
    avg_dl = max(1.0, sum(len(t) for t in doc_toks) / n_docs)
    df: Counter[str] = Counter()
    for toks in doc_toks:
        df.update(set(toks))

    scored: list[tuple[int, float]] = []
    for idx, toks in enumerate(doc_toks):
        tf = Counter(toks)
        dl = len(toks)
        bm25 = 0.0
        for qt in q_toks:
            freq = tf.get(qt, 0)
            if freq > 0:
                idf = math.log(1.0 + (n_docs - df[qt] + 0.5) / (df[qt] + 0.5))
                denom = freq + 1.5 * (0.25 + 0.75 * (dl / avg_dl))
                bm25 += idf * (freq * 2.5) / denom
        d_tri = _trigrams(docs[idx].get("text", ""))
        jaccard = len(q_tri & d_tri) / max(1, len(q_tri | d_tri))
        scored.append((idx, bm25 + jaccard))

    scored.sort(key=lambda item: (-item[1], item[0]))
    return [
        {
            "doc_id": docs[idx].get("doc_id", f"doc_{idx}"),
            "score": round(sc, 6),
            "text": docs[idx].get("text", ""),
        }
        for idx, sc in scored[:top_k]
    ]


def format_syntex_signal_py(
    past: list[str],
    current: str,
    future: list[str],
    ctx_pct: int = -88,
) -> str:
    """Pure-Python SYN-TEX filament signal formatter."""
    parts: list[str] = []
    n_past = len(past)
    for i, p in enumerate(past):
        parts.append(f"⟲[-{n_past - i}:{p}]")
    if past:
        parts.append("⤑")
    parts.append(f"●[0:{current}]◈")
    if future:
        parts.append("⤑")
        parts.append(" > ".join(f"◎[+{i + 1}:{f}]" for i, f in enumerate(future)))
    return f"[SYN-TEX::FILAMENT] {' '.join(parts)} ∷ OK ∅[{ctx_pct}% ctx]"
