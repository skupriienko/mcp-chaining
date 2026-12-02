"""Edge cases and Rust-vs-Python parity check for mcp-chaining."""

from __future__ import annotations

from mcp_chaining.rust_core import (
    bfs_shortest_path,
    bfs_shortest_path_py,
    format_syntex_signal,
    format_syntex_signal_py,
    rank_tools,
    rank_tools_py,
)


def main() -> None:
    assert bfs_shortest_path([], "a", "b") == []
    assert bfs_shortest_path([], "a", "a") == ["a"]
    assert rank_tools("q", [], top_k=3) == []

    edges = [("a", "b"), ("b", "c")]
    assert bfs_shortest_path(edges, "a", "c") == bfs_shortest_path_py(edges, "a", "c")

    docs = [{"doc_id": "t1", "text": "security scanner"}, {"doc_id": "t2", "text": "docs"}]
    assert rank_tools("security", docs, top_k=2) == rank_tools_py("security", docs, top_k=2)
    assert format_syntex_signal(["p"], "cur", ["f"]) == format_syntex_signal_py(["p"], "cur", ["f"])
    print("All edge cases and Rust/Python parity checks passed.")


if __name__ == "__main__":
    main()
