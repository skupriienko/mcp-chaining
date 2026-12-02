# Usage and Examples

## Python API

```python
from mcp_chaining import PortableToolGraph, FSMSequenceRunner
from mcp_chaining.rust_core import backend_info, bfs_shortest_path, rank_tools

graph = PortableToolGraph()
friends = graph.get_friends("context-mode/ctx_execute")
print([f["target_tool"] for f in friends])

runner = FSMSequenceRunner()
res = runner.run_subloop("Audit dependencies for security vulnerabilities")
print(res["synthesis"])
```

See `examples/` for runnable scripts.
