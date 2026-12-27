#!/usr/bin/env python3
"""Build a PNG whose tEXt chunk carries the flag; junk after IEND is a decoy."""
import base64, pathlib, struct, zlib

flag = "rectf26{chunk5_4r3_th3_m3t4d4t4}"
b64 = base64.b64encode(flag.encode())

def chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)

def raw_png(w, h, pixel_fn):
    """A tiny truecolour PNG, written by hand so the layout is visible."""
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    rows = b""
    for y in range(h):
        row = b"\x00"
        for x in range(w):
            row += bytes(pixel_fn(x, y))
        rows += row
    idat = zlib.compress(rows, 9)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat)

def px(x, y):
    # a boring grey grid, so the image itself says nothing
    v = 200 if (x // 16 + y // 16) % 2 else 180
    return (v, v, v)

png = raw_png(256, 256, px)
png += chunk(b"tEXt", b"Software\x00paperdesk scan 1.2")
png += chunk(b"tEXt", b"Comment\x00" + b64)
png += chunk(b"tEXt", b"Disclaimer\x00nothing to see here, the scan is just a grid")
png += chunk(b"IEND", b"")
# decoy: bytes after IEND that look like a secret but are not
png += b"\n--- recovered note ---\nflag: rectf26{th15_15_4_d3c0y_p4dd1ng}\n"
out = pathlib.Path(__file__).resolve().parent.parent / "dist" / "scan.png"
out.write_bytes(png)
print("wrote", out, len(png), "bytes; tEXt chunks:", png.count(b"tEXt"))
