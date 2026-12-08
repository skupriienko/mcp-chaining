# mcp-chaining Technical Specification

## 1. Purpose and Scope
`mcp-chaining` orchestrates multi-step MCP server, CLI, and script workflows inside a bounded FSM sub-loop (`REASONING -> DOCS -> COMPUTE -> GATE -> SYNTHESIS`) backed by a SQLite FTS5 + NetworkX tool topology mesh (`COMPLEMENTS`, `OPPOSES`, `PIPES_TO`). It keeps intermediate tool payloads out of the main LLM prompt and returns a derived synthesis.

## 2. Public Interfaces

### Python API (`mcp_chaining`)
- `PortableToolGraph`: Manages tool nodes and directed edges (`get_friends()`, opponents, shortest-path routing).
- `FSMSequenceRunner`: Executes the FSM sub-loop (`run_subloop(query, ...)`) with `OPPOSES` critique gates and bounded synthesis output.
- `ToolFilamentThread`, `FilamentSlidingWindow`, `FilamentBranch`, `FilamentNode`, `SynTexFormatter`: Sliding-window telemetry (`--backward`, `--forward`) and SYN-TEX signal formatting.
- Database helpers: `init_db()`, `get_db_path()`.
- Enums: `BranchKind`, `NodeStatus`.

### CLI (`mcp-chain`)
- `mcp-chain init`: Initialize mesh SQLite database and seed defaults.
- `mcp-chain summary`: Show tool graph topology and registered counts.
- `mcp-chain friends <tool>`: Find complementary partner tools (`COMPLEMENTS`).
- `mcp-chain opponents <tool>`: Find adversarial critique gates (`OPPOSES`).
- `mcp-chain onboard`: Print/setup agent integration rules.
- `mcp-chain run "<goal>" [--intent ...] [--backward N] [--forward N] [--signals]`: Execute autonomous FSM sub-loop.
- `mcp-chain benchmark`: Run built-in evaluation benchmark.

## 3. Rust Core & Fallback (`mcp-chaining-rs`)
- `rust/src/lib.rs` and `rust/src/main.rs` enforce `#![forbid(unsafe_code)]` with zero external crates.
- Binary-framed stdio `--worker` operations:
  - `op = 1`: `bfs_shortest_path` — deterministic breadth-first shortest path on directed tool edges.
  - `op = 2`: `rank_tools` — BM25 + character-trigram Jaccard ranking over tool descriptions.
  - `op = 3`: `format_syntex_signal` — dense SYN-TEX filament telemetry formatting.
- All operations have 1:1 pure-Python fallbacks in `mcp_chaining.rust_core.fallback`.

## 4. Invariants
- Zero `unsafe` code in Rust sources.
- All Rust worker operations degrade seamlessly to `mcp_chaining.rust_core.fallback` if `mcp-chaining-rs` is absent.
