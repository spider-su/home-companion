#!/usr/bin/env python3
"""Check actual LVGL output against the circular panel's safe area."""

from pathlib import Path
import struct
import sys


def verify_image(path):
    data = path.read_bytes()
    offset, = struct.unpack_from("<I", data, 10)
    width, height, planes, depth, compression = struct.unpack_from("<iiHHI", data, 18)
    if data[:2] != b"BM" or (width, abs(height), planes, compression) != (466, 466, 1, 0):
        raise ValueError(f"{path.name}: expected an uncompressed 466x466 BMP")
    if depth not in (24, 32):
        raise ValueError(f"{path.name}: unexpected pixel depth {depth}")
    pixel_bytes = depth // 8
    stride = (width * pixel_bytes + 3) & ~3
    visible = 0
    for y in range(abs(height)):
        for x in range(width):
            i = offset + y * stride + x * pixel_bytes
            if data[i:i + 3] == b"\0\0\0":
                continue
            if (x - 232.5) ** 2 + (y - 232.5) ** 2 >= 226 ** 2:
                raise ValueError(f"{path.name}: pixel ({x}, {y}) is outside the safe area")
            visible += 1
    if visible < 3000:
        raise ValueError(f"{path.name}: UI did not render")


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    expected = {f"{i:02}.bmp" for i in range(1, 10)} | {"restart-confirmation.bmp"}
    images = {path.name: path for path in directory.glob("*.bmp")}
    if images.keys() != expected:
        raise SystemExit(f"Unexpected screenshot set: {sorted(images)}")
    for name in sorted(images):
        verify_image(images[name])
    if len({path.read_bytes() for path in images.values()}) != len(expected):
        raise SystemExit("Some views rendered identical screenshots")
    print("Nine pages and the restart confirmation rendered inside the 452px safe circle.")
