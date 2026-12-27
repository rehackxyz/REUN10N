#!/usr/bin/env python3
"""Hide the flag in the least significant bits of a PNG, length-prefixed."""
import pathlib, struct
from PIL import Image

flag = b"rectf26{l5b_15_n0t_4_5t3g05auru5}"
payload = struct.pack(">I", len(flag)) + flag
bits = "".join(f"{b:08b}" for b in payload)

img = Image.new("RGB", (160, 120))
px = img.load()
seed = 0x1234
flat = []
for y in range(120):
    for x in range(160):
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        v = 60 + (seed >> 16) % 120
        flat.append((v, v + 10, v - 10))
img.putdata([(r, g, b) for r, g, b in flat])

out = [(r & ~1, g & ~1, b & ~1) for r, g, b in flat]
for i, bit in enumerate(bits):
    r, g, b = out[i]
    out[i] = (r | int(bit), g, b)          # one bit per pixel, red channel
img.putdata(out)
dst = pathlib.Path(__file__).resolve().parent.parent / "dist" / "poster.png"
img.save(dst)
print("wrote", dst, "payload bits", len(bits), "capacity", 160 * 120)
