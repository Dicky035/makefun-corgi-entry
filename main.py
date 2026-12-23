#!/usr/bin/env python3
"""Corgi Noodle Orbit — entry hand-in program.

The artwork lives beside this file as corgi-noodle-orbit.jpg (1024x1024
JPEG). The make.fun gate reads one image from /output/entry.png and
requires a whole PNG/JPEG of at most 1 MiB and 1024x1024, so this
program validates the artwork against that gate before staging it,
writes atomically, and verifies the staged copy byte for byte.
Outside the grader, MAKEFUN_OUTPUT_DIR can point at a local folder
for testing.
"""

import hashlib
import os
import struct
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
ARTWORK = REPO_ROOT / "corgi-noodle-orbit.jpg"
MAX_BYTES = 1024 * 1024
MAX_DIMENSION = 1024


def output_dir() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(configured) if configured else Path("/output")


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) from the JPEG start-of-frame segment."""
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        raise SystemExit("entry artwork is not a JPEG")
    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            raise SystemExit("entry artwork JPEG is malformed")
        marker = data[offset + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame
            height, width = struct.unpack_from(">HH", data, offset + 5)
            return width, height
        if marker == 0xDA:  # start of scan: no frame header found
            break
        segment_length = struct.unpack_from(">H", data, offset + 2)[0]
        offset += 2 + segment_length
    raise SystemExit("entry artwork JPEG has no frame header")


def validate_artwork() -> bytes:
    if not ARTWORK.is_file():
        raise SystemExit(f"entry artwork missing: {ARTWORK.name}")
    data = ARTWORK.read_bytes()
    if len(data) > MAX_BYTES:
        raise SystemExit(
            f"entry artwork is {len(data)} bytes, over the 1 MiB gate"
        )
    width, height = jpeg_dimensions(data)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise SystemExit(
            f"entry artwork is {width}x{height}, over the 1024x1024 gate"
        )
    return data


def main() -> None:
    data = validate_artwork()
    destination = output_dir()
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / "entry.png"
    staging = destination / ".entry.png.tmp"
    staging.write_bytes(data)
    os.replace(staging, target)
    staged = target.read_bytes()
    if hashlib.sha256(staged).digest() != hashlib.sha256(data).digest():
        raise SystemExit("staged entry does not match the artwork")
    print(f"Corgi Noodle Orbit staged at {target} ({len(staged)} bytes)")


if __name__ == "__main__":
    main()
