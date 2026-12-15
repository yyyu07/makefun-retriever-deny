#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

Copies the bundled entry.png to /output/entry.png after validating
that it is a real PNG, at most 1 MiB, and at most 1024x1024.
"""
import shutil
import struct
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
MAX_DIMENSION = 1024


def validate_png(path: Path) -> tuple[int, int, int]:
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with the PNG signature")
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("entry.png is missing a valid IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(f"entry.png is {width}x{height}, over 1024x1024")
    if b"IEND" not in data[-16:]:
        raise ValueError("entry.png is truncated: no IEND chunk at the end")
    return width, height, len(data)


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        raise FileNotFoundError(f"missing bundled image: {source}")
    width, height, size = validate_png(source)
    destination = Path("/output/entry.png")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    # Re-validate the copy so a truncated write cannot pass silently.
    validate_png(destination)
    print(f"Wrote {destination} ({width}x{height}, {size} bytes)")


if __name__ == "__main__":
    main()
