import os
import tempfile
from pathlib import Path

from minibox.image import import_dir, list_images, get_rootfs


def test_import_dir():
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "root"
        src.mkdir()
        (src / "hello.txt").write_text("hi")
        os.environ["MINIBOX_ROOT"] = str(Path(td) / "store")
        name = import_dir("testimg", str(src))
        assert name == "testimg"
        assert "testimg" in list_images()
        rf = get_rootfs("testimg")
        assert (rf / "hello.txt").read_text() == "hi"