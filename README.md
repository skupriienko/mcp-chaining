# mcp-chaining

[![Version](https://img.shields.io/badge/version-1.2.1-blue.svg)](https://github.com/skupriienko/mcp-chaining/releases/tag/v1.2.1)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Python: 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](pyproject.toml)
[![CI](https://github.com/skupriienko/mcp-chaining/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/mcp-chaining/actions)

Serial tool calling dumps raw JSON and HTML into LLM prompts, causing context rot and trial-and-error tool guessing. `mcp-chaining` chains MCP servers, CLIs, and scripts through an FSM sub-loop (`REASONING -> DOCS -> COMPUTE -> GATE -> SYNTHESIS`), a SQLite FTS5 + NetworkX tool mesh (`COMPLEMENTS`, `OPPOSES`, `PIPES_TO`), and a `#![forbid(unsafe_code)]` Rust worker.

## Installation

```bash
cargo build --release --manifest-path rust/Cargo.toml
pip install -e . --no-build-isolation --no-deps
```

Optional NetworkX graph extra:

```bash
pip install -e ".[graph]" --no-build-isolation --no-deps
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

## Technical Architecture & Specialist Reference

- **Spec & Architecture:** See [docs/spec.md](docs/spec.md) and [docs/ARCHITECTURE_AND_RATIONALE.md](docs/ARCHITECTURE_AND_RATIONALE.md).
- **Pure-Safe-Rust Worker (`mcp-chaining-rs`):** `#![forbid(unsafe_code)]` with zero external crates over binary-framed stdio: `bfs_shortest_path` (`op=1`), `rank_tools` BM25 + character-trigram Jaccard (`op=2`), and `format_syntex_signal` (`op=3`), with 1:1 pure-Python fallbacks in `mcp_chaining.rust_core.fallback`.
- **FSM & Tool Mesh:** Combines SQLite FTS5 and NetworkX directed topology (`COMPLEMENTS`, `OPPOSES`, `PIPES_TO`) with SYN-TEX sliding-window telemetry (`--backward`, `--forward`).

## Testing & Verification

```bash
cargo test --manifest-path rust/Cargo.toml
pytest -q -W error
```

## When NOT to Use

Do **not** use `mcp-chaining` for single-step direct tool invocations or unmanaged external network proxies without a bounded DAG topology.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Distributed under the [Apache-2.0 License](LICENSE). See [NOTICE](NOTICE).
