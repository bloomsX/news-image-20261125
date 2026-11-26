#!/usr/bin/env python3
"""Entrypoint: place the finished front page where the harness expects it.

The image is rendered by draw.py and stored as entry.png next to this
file. This script only copies that file into the output directory
($MAKEFUN_OUTPUT_DIR, default /output), creating the directory first
when it does not exist yet. The copy is byte-for-byte identical.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def main():
    if not os.path.isfile(SOURCE):
        print("error: %s not found; run draw.py first" % SOURCE,
              file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    size = os.path.getsize(dest)
    print("copied %s -> %s (%d bytes)" % (SOURCE, dest, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
