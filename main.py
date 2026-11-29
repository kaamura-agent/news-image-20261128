"""Entry program for make.fun bounty news-image-20261128.

"Sums up 28 November's world news in one image": the repository holds
the finished poster as entry.png, composed by build.py from a
generated photograph. This program verifies the poster is exactly
what the contest accepts - a PNG of at most 1024x1024 pixels and at
most 1 MiB - and copies it to /output/entry.png. Standard library
only, no network, deterministic: the same repository always yields
the same bytes.
"""
import hashlib
import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = os.path.join(HERE, "entry.png")


def png_size(path):
    """Read (width, height) from a PNG's IHDR chunk."""
    with open(path, "rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def verify(path):
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the 1 MiB limit")
    width, height = png_size(path)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry.png is {width}x{height}, over 1024x1024")
    return size, width, height


def main():
    size, width, height = verify(ENTRY)
    with open(ENTRY, "rb") as fh:
        data = fh.read()
    digest = hashlib.sha256(data).hexdigest()
    os.makedirs("/output", exist_ok=True)
    target = "/output/entry.png"
    with open(target, "wb") as fh:
        fh.write(data)
    print(f"wrote {target}: {size} bytes, {width}x{height}, sha256 {digest}")


if __name__ == "__main__":
    sys.exit(main())
