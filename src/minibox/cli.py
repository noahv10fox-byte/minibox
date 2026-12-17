"""CLI for Minibox."""

from __future__ import annotations

import argparse

from .image import import_dir, import_tar, list_images, get_rootfs
from .runtime import run_container


def main(argv=None):
    parser = argparse.ArgumentParser(prog="minibox")
    sub = parser.add_subparsers(dest="command", required=True)

    imp = sub.add_parser("import", help="Import an image from directory or tar")
    imp.add_argument("name")
    imp.add_argument("source")
    imp.add_argument("--tar", action="store_true")

    sub.add_parser("images", help="List images")

    run = sub.add_parser("run", help="Run a command in an image")
    run.add_argument("image")
    run.add_argument("--memory", type=int, default=None)
    run.add_argument("command", nargs=argparse.REMAINDER)

    args = parser.parse_args(argv)
    if args.command == "import":
        if args.tar:
            import_tar(args.name, args.source)
        else:
            import_dir(args.name, args.source)
        print(f"imported {args.name}")
        return 0
    if args.command == "images":
        for name in list_images():
            print(name)
        return 0
    if args.command == "run":
        cmd = args.command[1:] if args.command and args.command[0] == "--" else args.command
        if cmd and cmd[0] == "--":
            cmd = cmd[1:]
        if not cmd:
            cmd = ["/bin/sh"]
        return run_container(args.image, cmd, memory=args.memory)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())