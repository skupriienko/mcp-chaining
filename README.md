# mcp-chaining

[![Version](https://img.shields.io/badge/version-1.2.1-blue.svg)](https://github.com/skupriienko/mcp-chaining/releases/tag/v1.2.1)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Python: 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](pyproject.toml)
[![CI](https://github.com/skupriienko/mcp-chaining/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/mcp-chaining/actions)

**`mcp-chaining`** chains MCP servers, CLIs, and scripts through an FSM sub-loop (`REASONING -> DOCS -> COMPUTE -> GATE -> SYNTHESIS`), a SQLite FTS5 + NetworkX tool mesh (`COMPLEMENTS`, `OPPOSES`, `PIPES_TO`), and a `#![forbid(unsafe_code)]` Rust worker. It eliminates raw JSON/HTML context dumps and trial-and-error tool guessing.

## The Problem

Serial tool calling dumps raw JSON and HTML into LLM prompts, causing context rot and trial-and-error tool guessing across dozens of disconnected MCP servers.

```text
  MCP servers / CLIs / scripts
        |
        +--> PortableToolGraph (SQLite FTS5 + NetworkX: COMPLEMENTS / OPPOSES / PIPES_TO)
        |      +-- mcp-chaining-rs (bfs_shortest_path, BM25 + trigram Jaccard, SYN-TEX)
        |
        +--> FSMSequenceRunner: REASONING -> DOCS -> COMPUTE -> GATE -> SYNTHESIS
```

## Quickstart

```bash
mcp-chain init
mcp-chain summary
mcp-chain friends context7/query-docs
mcp-chain opponents context-mode/ctx_execute
mcp-chain run "Investigate security blast radius for auth dependency" --intent investigation --backward 2 --forward 2 --signals
mcp-chain benchmark
```

```python
from mcp_chaining import PortableToolGraph, FSMSequenceRunner

graph = PortableToolGraph()
friends = graph.get_friends("context-mode/ctx_execute")
print([f["target_tool"] for f in friends])

runner = FSMSequenceRunner()
result = runner.run_subloop("Audit dependencies for security vulnerabilities")
print(result["synthesis"])
```

Runnable examples in `examples/`:

```bash
python examples/01_quickstart.py
python examples/02_real_world_pipeline.py
python examples/03_edge_cases_and_benchmark.py
```

## Installation

```bash
cargo build --release --manifest-path rust/Cargo.toml
pip install -e . --no-build-isolation --no-deps
```

Optional NetworkX graph extra:

```bash
pip install -e ".[graph]" --no-build-isolation --no-deps
```

## CLI & API

| Interface | Command / Method | Purpose |
| :--- | :--- | :--- |
| CLI Init/Summary | `mcp-chain init` / `mcp-chain summary` | Initialize and inspect the portable tool mesh |
| CLI Topology | `mcp-chain friends <tool>` / `opponents <tool>` | Query `COMPLEMENTS` and `OPPOSES` edges |
| CLI Run | `mcp-chain run "<task>" --intent <name> --backward 2 --forward 2 --signals` | Execute FSM sub-loop with SYN-TEX telemetry |
| CLI Benchmark | `mcp-chain benchmark` | Benchmark Rust worker vs Python fallback |
| Python API | `PortableToolGraph.get_friends()` | Retrieve complementary tools |
| Python API | `FSMSequenceRunner.run_subloop()` | Run `REASONING -> DOCS -> COMPUTE -> GATE -> SYNTHESIS` |

## Benchmarks

`mcp-chaining-rs` (`#![forbid(unsafe_code)]`, zero external crates) communicates over binary-framed stdio: `bfs_shortest_path` (`op=1`), `rank_tools` BM25 + character-trigram Jaccard (`op=2`), and `format_syntex_signal` (`op=3`), with 1:1 pure-Python fallbacks in `mcp_chaining.rust_core.fallback`. Run `mcp-chain benchmark` for local measurements.

## Competitive Comparison Matrix

| Capability | `mcp-chaining` | `MetaMCP` | `ToolHive` | `FastMCP` | `LangGraph` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| SQLite FTS5 + NetworkX tool mesh | Yes | No | Semantic search | No | No |
| Explicit `COMPLEMENTS`/`OPPOSES`/`PIPES_TO` edges | Yes | No | No | No | No |
| Built-in FSM sub-loop with SYN-TEX signals | Yes | No | No | No | Manual |
| Pure-Safe-Rust worker (`forbid(unsafe)`) + fallback | Yes | No | Go/K8s | No | No |
| Zero runtime Python dependencies (`dependencies = []`) | Yes | Docker/Node | Go/K8s | Moderate | Heavy |

## When NOT to Use

Do **not** use `mcp-chaining` for single-step direct tool invocations or unmanaged external network proxies without a bounded DAG topology.

## Docs & Verification

```bash
cargo test --manifest-path rust/Cargo.toml
pytest -q -W error
```

- [Architecture](docs/ARCHITECTURE.md)
- [Competitive Research](docs/COMPETITIVE_RESEARCH.md)
- [Spec](docs/spec.md)
- [Architecture & Rationale](docs/ARCHITECTURE_AND_RATIONALE.md)

Maintainer: Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Distributed under the [Apache-2.0 License](LICENSE). See [NOTICE](NOTICE).
