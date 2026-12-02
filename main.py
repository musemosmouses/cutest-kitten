#!/usr/bin/env python3
"""Flowerpot Kitten — Cutest Kitten Picture Showdown.

The entry ships one AI-generated picture, kitten.jpg: a tiny ginger
kitten sitting in a terracotta flowerpot, looking up with huge round
amber eyes, a small pink blossom on its head, soft green leaves
framing the pot, warm golden morning light. This program copies that
picture, byte for byte, to the output path the grader reads.

Deterministic by design: no network, no clock, no randomness, no
model calls. The same asset always produces the same output file.
Before copying, the program checks the two caps the kit seals in
competition.yaml: at most 1 MiB and at most 1024 by 1024 pixels.
"""

import os
import shutil
import struct

ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kitten.jpg")
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def jpeg_size(path):
    """Return (width, height) of a JPEG, parsed from its SOF marker.

    Only the standard library is used. Raises ValueError when the
    file is not a JPEG or no frame header is found.
    """
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:2] != b"\xff\xd8":
        raise ValueError("asset is not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            raise ValueError("broken JPEG marker stream")
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no JPEG frame header found")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    size = os.path.getsize(ASSET)
    if size > MAX_BYTES:
        raise SystemExit(f"kitten.jpg is {size} bytes, over the 1 MiB cap")
    width, height = jpeg_size(ASSET)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"kitten.jpg is {width}x{height}, over the 1024 cap")
    shutil.copyfile(ASSET, target)
    if os.path.getsize(target) != size:
        raise SystemExit("entry.png copy size mismatch")
    print(f"wrote {target} ({width}x{height}, {size} bytes)")


if __name__ == "__main__":
    main()

