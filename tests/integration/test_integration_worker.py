"""Integration tests for mcp-chaining graph, runner, and zero-unsafe invariant."""

from __future__ import annotations

from pathlib import Path

from mcp_chaining import FSMSequenceRunner, PortableToolGraph


def test_zero_unsafe_and_zero_c_abi_invariant() -> None:
    repo = Path(__file__).resolve().parents[2]
    if repo.name == "mutants":
        repo = repo.parent
    rs_files = list((repo / "rust" / "src").rglob("*.rs"))
    assert rs_files
    for sf in rs_files:
        txt = sf.read_text(encoding="utf-8")
        assert "#![forbid(unsafe_code)]" in txt
        for tok in ('extern "C"', "cdylib", "ctypes", "pyo3", "unsafe ", "unsafe{"):
            assert tok not in txt

    cargo_toml = (repo / "rust" / "Cargo.toml").read_text(encoding="utf-8")
    assert "cdylib" not in cargo_toml

    for pf in (repo / "src").rglob("*.py"):
        txt = pf.read_text(encoding="utf-8")
        assert "ctypes" not in txt
        assert "cdylib" not in txt


def test_graph_and_runner_integration(tmp_path: Path) -> None:
    db_file = tmp_path / "mesh.db"
    graph = PortableToolGraph(db_path=db_file)
    friends = graph.get_friends("context-mode/ctx_execute")
    assert isinstance(friends, list)

    runner = FSMSequenceRunner(db_path=db_file)
    res = runner.run_subloop("Audit dependencies")
    assert "synthesis" in res
