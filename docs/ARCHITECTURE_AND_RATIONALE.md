# Architecture and Rationale (`mcp-chaining v1.2.0`)

## Pure-Safe-Rust Worker (`#![forbid(unsafe_code)]`)

`mcp-chaining` pairs its SQLite FTS5 + `FSMSequenceRunner` orchestration with a zero-dependency pure-safe-Rust worker (`mcp-chaining-rs --worker`) compiled with `#![forbid(unsafe_code)]` in both `rust/src/lib.rs` and `rust/src/main.rs`.

### Binary-Framed Stdio Operations

- `op = 1`: `bfs_shortest_path` — deterministic breadth-first shortest path on directed tool edges.
- `op = 2`: `rank_tools` — BM25 + character-trigram Jaccard ranking over tool descriptions.
- `op = 3`: `format_syntex_signal` — dense SYN-TEX filament telemetry formatting.

All operations have 1:1 pure-Python fallbacks in `src/mcp_chaining/rust_core/fallback.py`.
