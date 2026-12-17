"""OCI-like image store for Minibox."""

from __future__ import annotations

import json
import os
import shutil
import tarfile
from pathlib import Path


def store_root() -> Path:
    base = Path(os.environ.get("MINIBOX_ROOT", Path.home() / ".minibox"))
    base.mkdir(parents=True, exist_ok=True)
    return base


def images_dir() -> Path:
    d = store_root() / "images"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _index_path() -> Path:
    return images_dir() / "index.json"


def _load_index() -> dict:
    p = _index_path()
    if p.exists():
        return json.loads(p.read_text())
    return {"images": {}}


def _save_index(data: dict) -> None:
    _index_path().write_text(json.dumps(data, indent=2))


def import_dir(name: str, source_dir: str) -> str:
    """Import a directory as an image."""
    src = Path(source_dir)
    if not src.is_dir():
        raise ValueError("source must be a directory")
    img_dir = images_dir() / name
    if img_dir.exists():
        shutil.rmtree(img_dir)
    img_dir.mkdir(parents=True)
    rootfs = img_dir / "rootfs"
    shutil.copytree(src, rootfs)
    data = _load_index()
    data["images"][name] = {"type": "dir", "source": str(src.resolve())}
    _save_index(data)
    return name


def import_tar(name: str, tar_path: str) -> str:
    src = Path(tar_path)
    if not src.is_file():
        raise ValueError("tarball not found")
    img_dir = images_dir() / name
    if img_dir.exists():
        shutil.rmtree(img_dir)
    img_dir.mkdir(parents=True)
    rootfs = img_dir / "rootfs"
    rootfs.mkdir()
    with tarfile.open(src, "r:*") as tf:
        tf.extractall(rootfs)
    data = _load_index()
    data["images"][name] = {"type": "tar", "source": str(src.resolve())}
    _save_index(data)
    return name


def list_images() -> list[str]:
    data = _load_index()
    return sorted(data["images"].keys())


def get_rootfs(name: str) -> Path:
    img_dir = images_dir() / name
    rootfs = img_dir / "rootfs"
    if not rootfs.is_dir():
        raise ValueError(f"image not found: {name}")
    return rootfs