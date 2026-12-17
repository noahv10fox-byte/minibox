"""Container runtime execution for Minibox."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from .cgroups import apply_limits
from .image import get_rootfs


def _prepare_overlay(rootfs: Path, workdir: Path) -> Path:
    workdir.mkdir(parents=True, exist_ok=True)
    merged = workdir / "merged"
    upper = workdir / "upper"
    lower = rootfs
    for d in (merged, upper, (workdir / "work")):
        d.mkdir(parents=True, exist_ok=True)
    if os.geteuid() == 0 and shutil.which("mount"):
        try:
            subprocess.run(
                ["mount", "-t", "overlay", "overlay",
                 "-o", f"lowerdir={lower},upperdir={upper},workdir={workdir / 'work'}",
                 str(merged)],
                check=True, capture_output=True,
            )
            return merged
        except subprocess.CalledProcessError:
            pass
    if merged.exists():
        shutil.rmtree(merged)
    shutil.copytree(lower, merged)
    return merged


def run_container(image: str, command: list[str], *, memory: int | None = None, name: str = "container") -> int:
    rootfs = get_rootfs(image)
    workdir = Path("/tmp") / f"minibox-{name}"
    if workdir.exists():
        shutil.rmtree(workdir)
    merged = _prepare_overlay(rootfs, workdir)
    apply_limits(name, memory_bytes=memory)
    if os.geteuid() == 0 and shutil.which("unshare"):
        try:
            cmd = ["unshare", "--pid", "--fork", "--mount-proc", "chroot", str(merged)] + command
            proc = subprocess.run(cmd)
            _cleanup(workdir, merged)
            return proc.returncode
        except FileNotFoundError:
            pass
    try:
        proc = subprocess.run(command, cwd=str(merged))
        rc = proc.returncode
    except FileNotFoundError as exc:
        print(f"command not found: {exc}")
        rc = 127
    _cleanup(workdir, merged)
    return rc


def _cleanup(workdir: Path, merged: Path):
    if os.geteuid() == 0 and shutil.which("umount"):
        subprocess.run(["umount", str(merged)], capture_output=True)
    if workdir.exists():
        shutil.rmtree(workdir, ignore_errors=True)