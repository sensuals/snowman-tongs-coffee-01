"""Write the snowman coffee-queue picture to /output/entry.png.

The artwork ships beside this file as snowman.jpg, a 1024x1024 JPEG.
The harness gate accepts a whole PNG or JPEG of at most 1 MiB at
exactly 1024x1024 pixels, so the program checks the asset against
those limits before copying its bytes to the output path unchanged.
Copying byte for byte keeps two runs identical.
"""

import os
import struct
import sys

ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snowman.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_size(data):
    """Return (width, height) from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("asset is not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        pos += 2 + length
    raise ValueError("no JPEG frame header found")


def main():
    with open(ASSET, "rb") as handle:
        data = handle.read()
    if not data:
        raise ValueError("asset is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"asset is {len(data)} bytes, over the 1 MiB gate")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("asset JPEG is truncated")
    size = jpeg_size(data)
    if size != EXPECTED:
        raise ValueError(f"asset is {size[0]}x{size[1]}, gate wants 1024x1024")
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "wb") as handle:
        handle.write(data)
    print(f"wrote {OUTPUT}: {len(data)} bytes, {size[0]}x{size[1]} JPEG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
