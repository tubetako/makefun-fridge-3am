"""Write the entry image to /output/entry.png for the make.fun grader.

The artwork ships in this repository as fridge.png: a square illustration
of a fridge at 3 a.m., at most 1024x1024 and at most 1 MiB. This program
copies its bytes into a fresh output file so the result is writable and
readable by any user the grader runs as.
"""

import os
import struct
import zlib


def placeholder_png(size=1024):
    """A simple dark-blue PNG, only used before fridge.png is added."""
    rows = []
    for y in range(size):
        glow = max(0, 160 - abs(y - size // 3) // 3)
        row = bytes((10, 18, 48 + glow // 2)) * size
        rows.append(b"\x00" + row)
    raw = b"".join(rows)

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF
        )

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "fridge.png")
    if os.path.exists(source):
        with open(source, "rb") as handle:
            data = handle.read()
    else:
        data = placeholder_png()

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(out_dir):
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as handle:
        handle.write(data)
    os.chmod(target, 0o644)


if __name__ == "__main__":
    main()
