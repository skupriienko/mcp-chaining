"""Real-world tool ranking, shortest-path routing, and SYN-TEX signal pipeline."""

from __future__ import annotations

from mcp_chaining.rust_core import (
    bfs_shortest_path,
    format_syntex_signal,
    rank_tools,
)


def main() -> None:
    edges = [
        ("sequentialthinking", "query-docs"),
        ("query-docs", "ctx_execute"),
        ("ctx_execute", "osvScanner"),
        ("osvScanner", "ctx_search"),
    ]
    path = bfs_shortest_path(edges, "sequentialthinking", "ctx_search")
    print("Shortest path:", " -> ".join(path))

    tools = [
        {"doc_id": "osvScanner", "text": "Scan Python and Rust dependencies for CVEs"},
        {"doc_id": "ctx_execute", "text": "Execute sandboxed shell or Python batch script"},
        {"doc_id": "query-docs", "text": "Resolve library documentation and API references"},
    ]
    ranked = rank_tools("CVE security vulnerability scan", tools, top_k=2)
    print("Top ranked:", [r["doc_id"] for r in ranked])

    signal = format_syntex_signal(
        ["sequentialthinking", "query-docs"], "ctx_execute", ["osvScanner", "ctx_search"]
    )
    print("Signal:", signal)


if __name__ == "__main__":
    main()
