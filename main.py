#!/usr/bin/env python3
"""Entry point: copy the finished front page to /output/entry.png.

Runs in a bare python:3.13-slim sandbox with no Pillow and no fonts,
so this file uses only the standard library. The image is drawn
locally by render.py; this program only copies the bytes.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    if os.path.getsize(src) > 1048576:
        raise SystemExit("entry.png exceeds the 1 MiB limit")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
