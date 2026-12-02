"""Quickstart example for mcp-chaining v1.2.0."""

from __future__ import annotations

from mcp_chaining import FSMSequenceRunner, PortableToolGraph
from mcp_chaining.rust_core import backend_info


def main() -> None:
    print("Backend:", backend_info())
    graph = PortableToolGraph()
    friends = graph.get_friends("context-mode/ctx_execute")
    print("Complements:", [f["target_tool"] for f in friends])

    runner = FSMSequenceRunner()
    result = runner.run_subloop("Audit dependencies for security vulnerabilities")
    print("Synthesis:", result["synthesis"][:120])


if __name__ == "__main__":
    main()
