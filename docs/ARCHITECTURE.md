# Architecture: mcp-chaining

This document specifies the internal architecture, SQLite FTS5 + NetworkX tool mesh, FSM sub-loop runner, binary-framed Pure Safe Rust worker (`mcp-chaining-rs`), and AIAG-VDA FMEA for `mcp-chaining` (`v1.2.3`).

---

## 1. Architectural Overview

`mcp-chaining` is a **zero-runtime-dependency Python (`>=3.11`) MCP chaining and tool-mesh engine** (`dependencies = []`, optional `graph = ["networkx>=3.0"]`) accelerated by a Pure Safe Rust (`#![forbid(unsafe_code)]`) worker (`mcp-chaining-rs`). It replaces trial-and-error tool guessing and raw JSON/HTML context dumps with typed relational routing (`COMPLEMENTS`, `OPPOSES`, `PIPES_TO`) and a deterministic 5-stage FSM sub-loop.

---

## 2. End-to-End Tool-Mesh & FSM Pipeline

```text
  +----------------------------+     +----------------------------+
  | Query / Intent             | --> | cli.py (mcp-chain)         |
  | (init/summary/friends/run) |     | src/mcp_chaining/cli.py    |
  +----------------------------+     +----------------------------+
                                                  |
                                                  v
                                     +----------------------------+
                                     | PortableToolGraph          |
                                     | (db.py SQLite FTS5 +       |
                                     |  graph.py NetworkX edges)  |
                                     | COMPLEMENTS/OPPOSES/PIPES  |
                                     +----------------------------+
                                                  |
                          +-----------------------+-----------------------+
                          v                                               v
          +-------------------------------+               +-------------------------------+
          | mcp-chaining-rs (binary IPC)  |               | rust_core/fallback.py         |
          |  op=1: bfs_shortest_path      |               | (1:1 pure-Python parity)      |
          |  op=2: rank_tools (BM25+3g)   |               |                               |
          |  op=3: format_syntex_signal   |               |                               |
          +-------------------------------+               +-------------------------------+
                          |                                               |
                          +-----------------------+-----------------------+
                                                  v
                                     +----------------------------+
                                     | FSMSequenceRunner          |
                                     | (runner.py + filament.py)  |
                                     | REASONING -> DOCS ->       |
                                     | COMPUTE -> GATE -> SYNTH   |
                                     +----------------------------+
```

---

## 3. Core Module Responsibilities (`src/mcp_chaining/`)

| Module | Key Symbols / Responsibility |
| :--- | :--- |
| `src/mcp_chaining/db.py` | SQLite FTS5 persistence for tool catalog, metadata indexing, and fast lexical lookup with zero external database servers. |
| `src/mcp_chaining/graph.py` | `PortableToolGraph`, `get_friends()`: manages `COMPLEMENTS`, `OPPOSES`, and `PIPES_TO` directed edges with optional `networkx` integration. |
| `src/mcp_chaining/runner.py` | `FSMSequenceRunner`, `run_subloop()`: executes the deterministic `REASONING -> DOCS -> COMPUTE -> GATE -> SYNTHESIS` sub-loop. |
| `src/mcp_chaining/filament.py` | Compact SYN-TEX sliding-window signal formatting preventing raw JSON/HTML context dumps. |
| `src/mcp_chaining/cli.py` | `mcp-chain` CLI entrypoint (`init`, `summary`, `friends`, `opponents`, `run`, `benchmark`). |
| `src/mcp_chaining/rust_core/worker.py` | Binary-framed stdio bridge to `mcp-chaining-rs` (`op=1` BFS, `op=2` BM25+trigram Jaccard, `op=3` SYN-TEX). |
| `src/mcp_chaining/rust_core/fallback.py` | Pure-Python 1:1 parity fallback when `mcp-chaining-rs` is absent. |

---

## 4. Binary-Framed Rust Worker Protocol (`mcp-chaining-rs`)

`mcp-chaining-rs` compiles under `#![forbid(unsafe_code)]` with zero external crates and exposes three deterministic operations over a persistent binary-framed stdio pipe:

1. **`op=1` (`bfs_shortest_path`):** Finds the shortest executable tool chain across `PIPES_TO` edges without recursive call-stack overflow.
2. **`op=2` (`rank_tools`):** Hybrid BM25 + character-trigram Jaccard scoring for robust lexical tool discovery across typos and partial names.
3. **`op=3` (`format_syntex_signal`):** Formats compact, bounded SYN-TEX handoff signals so downstream LLM steps never ingest raw tool dumps.

---

## 5. Security & Reliability Invariants

- **Zero external DB daemon:** SQLite FTS5 runs entirely in-process on local files.
- **Fail-closed fallback:** Absence of `mcp-chaining-rs` transparently routes to `rust_core/fallback.py` with identical rankings and paths.
- **Bounded context exposure:** FSM sub-loop stages emit compact SYN-TEX signals rather than forwarding raw JSON/HTML payloads verbatim.

---

## 6. AIAG-VDA Failure Mode & Effects Analysis (FMEA)

| Failure Mode | Potential Effect | Root Cause | Severity | Mitigation | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Context rot from raw dumps | Truncated/hallucinated LLM step | Forwarding raw JSON/HTML | High | SYN-TEX signal compaction (`op=3`) | Runner unit tests |
| Wrong tool selection | Failed multi-step chain | Naive name match only | Medium | Hybrid BM25 + trigram Jaccard (`op=2`) | Ranking tests |
| Missing `networkx` extra | Import crash | Optional extra absent | Medium | Graceful stdlib-only graph path | Zero-dep install test |
| Missing Rust worker | Higher latency | Release binary unbuilt | Low | Automatic `rust_core/fallback.py` parity | Fallback test |
| Opposing tools chained | Contradictory side effects | Unchecked `OPPOSES` edge | High | Explicit `OPPOSES` topology check | Graph tests |
| Disconnected tool path | Unreachable target step | Missing `PIPES_TO` edge | Medium | `bfs_shortest_path` (`op=1`) returns explicit miss | BFS tests |

---

## 7. Exit Codes & Integration

| Exit Code | Meaning | Action |
| :--- | :--- | :--- |
| `0` | Tool mesh query or FSM sub-loop succeeded | Consume compact synthesis output |
| `1` | Graph lookup miss or sub-loop gate failure | Inspect returned JSON diagnostics |
| `2` | Invalid CLI flag or malformed invocation | Check `mcp-chain --help` |

---

## 8. Related Documentation

- [README](../README.md) — overview, quickstart, CLI/API, and competitive matrix
- [Competitive Research](COMPETITIVE_RESEARCH.md) — comparison vs MetaMCP, ToolHive, FastMCP, and LangGraph

## 9. Maintenance & Re-Evaluation Cadence

- Review protocol alignment against the official MCP specification (`2025-11-25`) on every minor release.
- Re-verify `rust_core/fallback.py` parity whenever `op=1..3` wire framing changes.
