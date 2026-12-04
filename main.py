#!/usr/bin/env python3
"""Entry point for the news-image-20261204 submission.

Copies the rendered front page (entry.png, produced by build.py) into
the output directory requested by the harness.

Usage:
    MAKEFUN_OUTPUT_DIR=out python3 main.py
    # writes out/entry.png (default: /output/entry.png)

Standard library only.
"""

import os
import shutil
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    if not src.is_file():
        raise SystemExit(f"entry.png not found next to main.py; run build.py first ({src})")
    if src.stat().st_size == 0:
        raise SystemExit(f"entry.png is empty ({src})")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    shutil.copyfile(src, dst)
    print(f"copied {src} ({src.stat().st_size} bytes) -> {dst}")


if __name__ == "__main__":
    main()
