"""Fuzz tests for empty, boundary, and malformed inputs in mcp_chaining.rust_core."""

from __future__ import annotations

import pytest

from mcp_chaining.rust_core import (
    bfs_shortest_path,
    format_syntex_signal,
    rank_tools,
)


def test_fuzz_empty_and_self_loops() -> None:
    assert bfs_shortest_path([], "a", "b") == []
    assert bfs_shortest_path([], "a", "a") == ["a"]
    assert bfs_shortest_path([("a", "a")], "a", "b") == []
    assert rank_tools("", [], top_k=5) == []
    assert rank_tools("q", [{"doc_id": "x", "text": "y"}], top_k=0) == []


@pytest.mark.parametrize("ctx_pct", [-100, -88, 0, 50])
def test_fuzz_syntex_ctx(ctx_pct: int) -> None:
    sig = format_syntex_signal([], "node", [], ctx_pct=ctx_pct)
    assert f"∅[{ctx_pct}% ctx]" in sig


@pytest.mark.fuzz_long
def test_fuzz_long_tool_catalog() -> None:
    docs = [{"doc_id": f"tool_{i}", "text": f"tool_{i} security scan {i % 7}"} for i in range(250)]
    res = rank_tools("security scan", docs, top_k=10)
    assert len(res) == 10
