"""Unit tests for mcp_chaining.rust_core and fallback parity."""

from __future__ import annotations

from pathlib import Path

from mcp_chaining.rust_core import (
    backend_info,
    bfs_shortest_path,
    bfs_shortest_path_py,
    close_worker,
    format_syntex_signal,
    format_syntex_signal_py,
    rank_tools,
    rank_tools_py,
)


def test_backend_available() -> None:
    info = backend_info()
    assert info["backend"] == "rust"
    assert info["available"] is True
    assert Path(info["binary_path"]).is_file()
    assert Path(info["library_path"]).is_file()


def test_bfs_and_rank_and_syntex_parity() -> None:
    close_worker()
    edges = [("a", "b"), ("b", "c"), ("a", "d"), ("d", "c")]
    assert bfs_shortest_path(edges, "a", "c") == ["a", "b", "c"]
    assert bfs_shortest_path_py(edges, "a", "c") == ["a", "b", "c"]

    docs = [
        {"doc_id": "osv", "text": "security vulnerability scanner"},
        {"doc_id": "docs", "text": "library documentation lookup"},
    ]
    assert rank_tools("security scanner", docs, top_k=1)[0]["doc_id"] == "osv"
    assert rank_tools_py("security scanner", docs, top_k=1)[0]["doc_id"] == "osv"

    sig = format_syntex_signal(["seq"], "ctx_execute", ["osv"], ctx_pct=-88)
    assert sig == format_syntex_signal_py(["seq"], "ctx_execute", ["osv"], ctx_pct=-88)
    assert "●[0:ctx_execute]◈" in sig
