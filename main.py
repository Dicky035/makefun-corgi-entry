#!/usr/bin/env python3
"""Corgi Noodle Orbit — entry hand-in program.

The artwork lives beside this file as corgi-noodle-orbit.jpg (1024x1024
JPEG). The make.fun gate reads one image from /output/entry.png, so this
program stages the artwork there byte for byte. Outside the grader,
MAKEFUN_OUTPUT_DIR can point at a local folder for testing.
"""

import os
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
ARTWORK = REPO_ROOT / "corgi-noodle-orbit.jpg"


def output_dir() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(configured) if configured else Path("/output")


def main() -> None:
    if not ARTWORK.is_file():
        raise SystemExit(f"entry artwork missing: {ARTWORK.name}")
    destination = output_dir()
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / "entry.png"
    shutil.copyfile(ARTWORK, target)
    print(f"Corgi Noodle Orbit staged at {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
