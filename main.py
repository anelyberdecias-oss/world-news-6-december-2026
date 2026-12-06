#!/usr/bin/env python3
"""Entry program for make.fun's "Sum up 6 December's world news in one image".

The repository ships the finished picture as entry.png: a newspaper front
page for Sunday 6 December 2026, drawn from scratch by generate_image.py
out of that day's twice-checked news reports (see SOURCES.md).

This program's job is only to deliver those exact bytes to the grader as
/output/entry.png. It uses nothing but the Python 3.13 standard library,
touches no network, and reads no file besides the picture beside it, so
two runs always write identical bytes. For local runs, the environment
variable MAKEFUN_OUTPUT_DIR stands in for /output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

After copying, it re-reads the picture and warns on stderr about every
gate limit the picture is past (over 1 MiB, over 1024 x 1024 pixels, or
not a PNG/JPEG at all), so a bad asset is caught at run time, not at
the gate.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def picture_size(data):
    """(width, height) read from a PNG IHDR or a JPEG frame header, else None."""
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        return struct.unpack(">II", data[16:24])
    if len(data) >= 3 and data[:3] == b"\xff\xd8\xff":
        at = 2
        while at + 9 <= len(data) and data[at] == 0xFF:
            marker = data[at + 1]
            if marker == 0xFF:
                at += 1
            elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
                at += 2
            elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height, width = struct.unpack(">HH", data[at + 5:at + 9])
                return width, height
            elif marker in (0xD9, 0xDA):
                return None
            else:
                at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    return None


def gate_problems(data):
    """One line per gate limit the picture is past; empty when it is inside them all."""
    problems = []
    if len(data) > MAX_BYTES:
        problems.append(f"entry.png is {len(data):,} bytes, over the {MAX_BYTES:,}-byte cap")
    size = picture_size(data)
    if size is None:
        problems.append("entry.png is neither a PNG nor a JPEG whose size can be read")
    else:
        width, height = size
        if width > MAX_SIDE or height > MAX_SIDE:
            problems.append(f"entry.png is {width}x{height} pixels, over the {MAX_SIDE}x{MAX_SIDE} cap")
        if width < 1 or height < 1:
            problems.append(f"entry.png is {width}x{height} pixels, under the 1x1 floor")
    return problems


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(PICTURE, target)
    # The grader reads the output as a different user than the program runs
    # as, so leave the copied picture readable by everyone.
    try:
        os.chmod(target, 0o644)
    except OSError:
        pass
    for problem in gate_problems(PICTURE.read_bytes()):
        print(f"main.py: {problem}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
