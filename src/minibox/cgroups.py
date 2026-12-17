"""Cgroup helpers for Minibox."""

from __future__ import annotations

import os
from pathlib import Path


def cgroup_available() -> bool:
    return Path("/sys/fs/cgroup").is_dir()


def apply_limits(name: str, memory_bytes: int | None = None, cpu_quota: int | None = None) -> str | None:
    """Best-effort cgroup v2 limits. Returns cgroup path or None."""
    if not cgroup_available():
        return None
    cg_root = Path("/sys/fs/cgroup")
    if (cg_root / "cgroup.controllers").exists():
        target = cg_root / f"minibox-{name}"
        try:
            target.mkdir(exist_ok=True)
            if memory_bytes is not None:
                (target / "memory.max").write_text(str(memory_bytes))
            if cpu_quota is not None:
                (target / "cpu.max").write_text(f"{cpu_quota} 100000")
            return str(target)
        except (OSError, PermissionError):
            return None
    return None