"""Property-based parity tests between mcp-chaining-rs worker and Python fallback."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from mcp_chaining.rust_core import (
    bfs_shortest_path,
    bfs_shortest_path_py,
    rank_tools,
    rank_tools_py,
)


@given(
    edges=st.lists(
        st.tuples(
            st.sampled_from(["a", "b", "c", "d", "e"]),
            st.sampled_from(["a", "b", "c", "d", "e"]),
        ),
        max_size=12,
    ),
)
@settings(max_examples=30, deadline=None)
def test_bfs_parity_property(edges: list[tuple[str, str]]) -> None:
    rs = bfs_shortest_path(edges, "a", "e")
    py = bfs_shortest_path_py(edges, "a", "e")
    assert len(rs) == len(py)
    if rs:
        assert rs[0] == "a" and rs[-1] == "e"


@given(
    query=st.text(
        alphabet=st.characters(codec="ascii", categories=("L", "N", "Zs")), min_size=1, max_size=30
    ),
    texts=st.lists(
        st.text(
            alphabet=st.characters(codec="ascii", categories=("L", "N", "Zs")),
            min_size=0,
            max_size=40,
        ),
        min_size=1,
        max_size=6,
    ),
)
@settings(max_examples=30, deadline=None)
def test_rank_tools_parity_property(query: str, texts: list[str]) -> None:
    docs = [{"doc_id": f"d{i}", "text": t} for i, t in enumerate(texts)]
    rs = rank_tools(query, docs, top_k=3)
    py = rank_tools_py(query, docs, top_k=3)
    assert [r["doc_id"] for r in rs] == [r["doc_id"] for r in py]
    for r_item, p_item in zip(rs, py, strict=True):
        assert abs(r_item["score"] - p_item["score"]) < 1e-4
