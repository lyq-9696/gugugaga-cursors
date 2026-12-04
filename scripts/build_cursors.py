#!/usr/bin/env python3
"""
Export multi-resolution Windows .cur files (32/48/64/128/256, 32bpp DIB + AND mask)
from 1024px transparent PNG masters and manifest.json.
"""

from __future__ import annotations

import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MASTER_DIR = ROOT / "cursor_assets" / "masters"
SIZES = [32, 48, 64, 128, 256]


def encode_dib_32bpp(img: Image.Image) -> bytes:
    """Encode an RGBA image into a 32bpp bottom-up DIB + 1bpp AND mask for .cur."""
    w, h = img.size
    arr = np.array(img.convert("RGBA"), dtype=np.uint8)
    # Bottom-up BGRA pixel data
    bgra = arr[::-1, :, [2, 1, 0, 3]].tobytes()

    # 1bpp AND mask (row padded to 32-bit / 4-byte boundary), bottom-up
    alpha_bottom_up = arr[::-1, :, 3]
    transparent = alpha_bottom_up < 16
    row_bytes = ((w + 31) // 32) * 4
    and_mask = bytearray(row_bytes * h)
    for y in range(h):
        row = transparent[y]
        for x in range(w):
            if row[x]:
                and_mask[y * row_bytes + (x >> 3)] |= 0x80 >> (x & 7)

    # BITMAPINFOHEADER (40 bytes): height is 2 * h (XOR + AND)
    header = struct.pack(
        "<IiiHHIIiiII",
        40,  # biSize
        w,  # biWidth
        h * 2,  # biHeight
        1,  # biPlanes
        32,  # biBitCount
        0,  # biCompression (BI_RGB)
        len(bgra) + len(and_mask),  # biSizeImage
        0,
        0,
        0,
        0,
    )
    return header + bgra + bytes(and_mask)


def write_cur(master_path: Path, out_path: Path, hotspot_256: list[int]) -> int:
    master = Image.open(master_path).convert("RGBA")
    images_data: list[tuple[int, int, int, bytes]] = []
    hx256, hy256 = hotspot_256

    for sz in SIZES:
        resized = master.resize((sz, sz), Image.Resampling.LANCZOS)
        dib = encode_dib_32bpp(resized)
        hx = max(0, min(sz - 1, int(round(hx256 * sz / 256.0))))
        hy = max(0, min(sz - 1, int(round(hy256 * sz / 256.0))))
        images_data.append((sz, hx, hy, dib))

    count = len(images_data)
    icon_dir = struct.pack("<HHH", 0, 2, count)  # type=2 (.CUR)
    offset = 6 + count * 16
    entries = bytearray()
    payload = bytearray()

    for sz, hx, hy, dib in images_data:
        dim = 0 if sz >= 256 else sz
        entries += struct.pack("<BBBBHHII", dim, dim, 0, 0, hx, hy, len(dib), offset)
        payload += dib
        offset += len(dib)

    blob = icon_dir + bytes(entries) + bytes(payload)
    out_path.write_bytes(blob)
    return len(blob)


def main() -> None:
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    built = 0
    for st in manifest["states"]:
        master_path = MASTER_DIR / st["master"]
        if not master_path.exists():
            print(f"SKIP {st['file']} (missing {st['master']})")
            continue
        size = write_cur(master_path, ROOT / st["file"], st["hotspot_256"])
        built += 1
        print(f"BUILT {st['file']} ({size} bytes, hotspot_256={st['hotspot_256']})")
    print(f"Done: built {built}/{len(manifest['states'])} .cur files.")


if __name__ == "__main__":
    main()
