"""Mutation-killing boundary tests for mcp_chaining.rust_core.fallback."""

from __future__ import annotations

from mcp_chaining.rust_core import (
    bfs_shortest_path_py,
    format_syntex_signal_py,
    rank_tools_py,
)


def test_mutation_bfs_shortest_hop_count() -> None:
    edges = [("a", "x"), ("x", "y"), ("y", "z"), ("a", "b"), ("b", "z")]
    assert bfs_shortest_path_py(edges, "a", "z") == ["a", "b", "z"]
    assert bfs_shortest_path_py(edges, "z", "a") == []
    assert bfs_shortest_path_py(edges, "a", "a") == ["a"]


def test_mutation_rank_tools_ordering() -> None:
    docs = [
        {"doc_id": "miss", "text": "banana smoothie"},
        {"doc_id": "hit", "text": "security vulnerability audit"},
    ]
    res = rank_tools_py("security audit", docs, top_k=1)
    assert len(res) == 1
    assert res[0]["doc_id"] == "hit"
    assert res[0]["score"] > 0.0


def test_mutation_syntex_signal_exact() -> None:
    sig = format_syntex_signal_py(["p2", "p1"], "cur", ["f1", "f2"], ctx_pct=-88)
    assert (
        sig
        == "[SYN-TEX::FILAMENT] ⟲[-2:p2] ⟲[-1:p1] ⤑ ●[0:cur]◈ ⤑ ◎[+1:f1] > ◎[+2:f2] ∷ OK ∅[-88% ctx]"
    )
