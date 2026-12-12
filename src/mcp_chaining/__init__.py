"""mcp-chaining: Autonomous FSM Sub-Loop Tool Chaining & NetworkX Mesh for AI Agents."""

from mcp_chaining.db import get_db_path, init_db
from mcp_chaining.filament import (
    BranchKind,
    FilamentBranch,
    FilamentNode,
    FilamentSlidingWindow,
    NodeStatus,
    SynTexFormatter,
    ToolFilamentThread,
)
from mcp_chaining.graph import PortableToolGraph
from mcp_chaining.runner import FSMSequenceRunner

__version__ = "1.2.2"

__all__ = [
    "BranchKind",
    "FSMSequenceRunner",
    "FilamentBranch",
    "FilamentNode",
    "FilamentSlidingWindow",
    "NodeStatus",
    "PortableToolGraph",
    "SynTexFormatter",
    "ToolFilamentThread",
    "__version__",
    "get_db_path",
    "init_db",
]
