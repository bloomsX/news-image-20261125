"""Ship the finished front page to the harness output folder.

Running this file copies the rendered ``entry.png`` that sits next to it
into the directory the harness expects. The destination comes from the
``MAKEFUN_OUTPUT_DIR`` environment variable; when that variable is
absent or empty the copy lands in ``/output``. The destination folder
is created on demand, and the copy preserves the image byte for byte,
so the file the harness grades is exactly the file the renderer made.

Usage:
    python3 main.py
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

IMAGE = "entry.png"
FALLBACK_DIR = "/output"
DIR_ENV_VAR = "MAKEFUN_OUTPUT_DIR"


def source_image() -> Path:
    """The rendered page beside this file."""
    return Path(__file__).resolve().parent / IMAGE


def output_dir() -> Path:
    """The harness output folder, honouring the environment."""
    configured = os.environ.get(DIR_ENV_VAR, "").strip()
    return Path(configured) if configured else Path(FALLBACK_DIR)


def ship(source: Path, dest_dir: Path) -> Path:
    """Copy *source* into *dest_dir*, creating it first if needed."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    target = dest_dir / source.name
    shutil.copyfile(source, target)
    return target


def run() -> int:
    source = source_image()
    if not source.is_file():
        print(f"missing rendered page: {source}", file=sys.stderr)
        return 1
    ship(source, output_dir())
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
