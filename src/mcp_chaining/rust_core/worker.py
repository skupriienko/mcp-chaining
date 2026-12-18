"""Persistent binary-framed stdio worker bridge for pure-safe-Rust mcp-chaining-rs."""

from __future__ import annotations

import atexit
import shutil
import struct
import subprocess  # nosec B404
import sys
import threading
from pathlib import Path
from typing import IO, Any

from .fallback import (
    bfs_shortest_path_py,
    format_syntex_signal_py,
    rank_tools_py,
)

_HEADER = struct.Struct("<BI")
_U32 = struct.Struct("<I")
_RANK_REC = struct.Struct("<Id")


def _find_binary() -> Path | None:
    exe = ".exe" if sys.platform == "win32" else ""
    bin_name = f"mcp-chaining-rs{exe}"
    here = Path(__file__).resolve()
    candidates = [
        here.parents[1] / bin_name,
        here.parents[3] / "rust" / "target" / "release" / bin_name,
        here.parents[3] / "rust" / "target" / "debug" / bin_name,
    ]
    if len(here.parents) > 4:
        candidates.append(here.parents[4] / "rust" / "target" / "release" / bin_name)
    for cand in candidates:
        if cand.is_file():
            return cand
    found = shutil.which(bin_name)
    return Path(found) if found else None


def _read_exact(stream: IO[bytes], n: int) -> bytes:
    chunk = stream.read(n)
    if len(chunk) == n:
        return chunk
    if not chunk:
        raise EOFError("mcp-chaining-rs worker closed pipe")
    buf = bytearray(chunk)
    while len(buf) < n:
        part = stream.read(n - len(buf))
        if not part:
            raise EOFError("mcp-chaining-rs worker closed pipe")
        buf.extend(part)
    return bytes(buf)


class _RustWorkerClient:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._bin_path = _find_binary()
        self._proc: subprocess.Popen[bytes] | None = None
        atexit.register(self.close)

    @property
    def binary_path(self) -> Path | None:
        return self._bin_path

    def _ensure_proc(self) -> subprocess.Popen[bytes] | None:
        if self._bin_path is None:
            return None
        if self._proc is not None and self._proc.poll() is None:
            return self._proc
        self._proc = subprocess.Popen(  # nosec B603
            [str(self._bin_path), "--worker"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
        )
        return self._proc

    def close(self) -> None:
        with self._lock:
            if self._proc is not None:
                try:
                    if self._proc.stdin:
                        self._proc.stdin.close()
                    if self._proc.stdout:
                        self._proc.stdout.close()
                    if self._proc.stderr:
                        self._proc.stderr.close()
                    self._proc.wait(timeout=2)
                except (OSError, subprocess.SubprocessError):
                    self._proc.kill()
                finally:
                    self._proc = None

    def request(self, op: int, payload: bytes) -> bytes:
        with self._lock:
            for attempt in range(2):
                proc = self._ensure_proc()
                if proc is None or proc.stdin is None or proc.stdout is None:
                    raise RuntimeError("mcp-chaining-rs binary not available")
                try:
                    frame = (
                        _HEADER.pack(op, len(payload)) + payload if payload else _HEADER.pack(op, 0)
                    )
                    proc.stdin.write(frame)
                    status, resp_len = _HEADER.unpack(_read_exact(proc.stdout, 5))
                    resp = _read_exact(proc.stdout, resp_len) if resp_len else b""
                    if status != 0:
                        raise RuntimeError(resp.decode("utf-8", errors="replace"))
                    return resp
                except (BrokenPipeError, EOFError, OSError):
                    self._proc = None
                    if attempt == 1:
                        raise
            raise RuntimeError("mcp-chaining-rs request failed")


_WORKER = _RustWorkerClient()


def close_worker() -> None:
    """Close the persistent mcp-chaining-rs worker process."""
    _WORKER.close()


def backend_info() -> dict[str, Any]:
    """Return active backend metadata."""
    bin_path = _WORKER.binary_path
    available = bin_path is not None
    path_str = str(bin_path) if available and bin_path is not None else ""
    return {
        "available": available,
        "backend": "rust" if available else "python",
        "binary_path": path_str,
        "library_path": path_str,
    }


def _pack_str(s: str) -> bytes:
    b = s.encode("utf-8")
    return _U32.pack(len(b)) + b


def bfs_shortest_path(
    edges: list[tuple[str, str]],
    start: str,
    target: str,
) -> list[str]:
    """Compute shortest path using pure-safe-Rust worker, with Python fallback."""
    if _WORKER.binary_path is None:
        return bfs_shortest_path_py(edges, start, target)
    parts = [_pack_str(start), _pack_str(target), _U32.pack(len(edges))]
    for u, v in edges:
        parts.append(_pack_str(u))
        parts.append(_pack_str(v))
    resp = _WORKER.request(1, b"".join(parts))
    (count,) = _U32.unpack_from(resp, 0)
    off = 4
    out: list[str] = []
    for _ in range(count):
        (slen,) = _U32.unpack_from(resp, off)
        off += 4
        out.append(resp[off : off + slen].decode("utf-8"))
        off += slen
    return out


def rank_tools(
    query: str,
    docs: list[dict[str, str]],
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """Rank tool descriptions using Rust BM25 + trigram Jaccard, with Python fallback."""
    if not docs or top_k <= 0:
        return []
    if _WORKER.binary_path is None:
        return rank_tools_py(query, docs, top_k=top_k)
    parts = [_U32.pack(max(1, top_k)), _pack_str(query), _U32.pack(len(docs))]
    for idx, d in enumerate(docs):
        parts.append(_pack_str(d.get("doc_id", f"doc_{idx}")))
        parts.append(_pack_str(d.get("text", "")))
    resp = _WORKER.request(2, b"".join(parts))
    (count,) = _U32.unpack_from(resp, 0)
    off = 4
    results: list[dict[str, Any]] = []
    for _ in range(count):
        idx, sc = _RANK_REC.unpack_from(resp, off)
        off += _RANK_REC.size
        d = docs[idx]
        results.append(
            {
                "doc_id": d.get("doc_id", f"doc_{idx}"),
                "score": round(sc, 6),
                "text": d.get("text", ""),
            }
        )
    return results


def format_syntex_signal(
    past: list[str],
    current: str,
    future: list[str],
    ctx_pct: int = -88,
) -> str:
    """Format a SYN-TEX filament signal via Rust worker, with Python fallback."""
    if _WORKER.binary_path is None:
        return format_syntex_signal_py(past, current, future, ctx_pct=ctx_pct)
    parts = [
        struct.pack("<i", ctx_pct),
        _pack_str(current),
        _U32.pack(len(past)),
        *(_pack_str(p) for p in past),
        _U32.pack(len(future)),
        *(_pack_str(f) for f in future),
    ]
    resp = _WORKER.request(3, b"".join(parts))
    return resp.decode("utf-8")
