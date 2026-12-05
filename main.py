#!/usr/bin/env python3
"""Entrypoint for news-image-20261205 (news-31).

Copies entry.png from this repo directory into the output directory.
Works from any CWD. Stdlib only, no network.
"""
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", str(HERE)))
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    src = bot_dir / "entry.png"
    if not src.is_file():
        raise SystemExit("entry.png not found in %s" % bot_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out_dir / "entry.png")


if __name__ == "__main__":
    main()
