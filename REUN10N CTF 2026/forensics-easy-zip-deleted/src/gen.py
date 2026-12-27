#!/usr/bin/env python3
"""A zip whose flag entry was 'deleted': local header stays, central dir does not."""
import pathlib, struct, zlib

flag = b"rectf26{d3l3t3d_3ntr13s_4r3_5t1ll_th3r3}\n"

def local(name: bytes, data: bytes) -> bytes:
    comp = zlib.compressobj(9, zlib.DEFLATED, -15)
    raw = comp.compress(data) + comp.flush()
    crc = zlib.crc32(data) & 0xffffffff
    hdr = struct.pack("<IHHHHHIIIHH", 0x04034b50, 20, 0, 8, 0, 0, crc,
                      len(raw), len(data), len(name), 0)
    return hdr + name + raw

def central(name: bytes, data: bytes, offset: int) -> bytes:
    comp = zlib.compressobj(9, zlib.DEFLATED, -15)
    raw = comp.compress(data) + comp.flush()
    crc = zlib.crc32(data) & 0xffffffff
    return struct.pack("<IHHHHHHIIIHHHHHII", 0x02014b50, 20, 20, 0, 8, 0, 0, crc,
                       len(raw), len(data), len(name), 0, 0, 0, 0, 0, offset) + name

entries = [
    (b"manifest.txt", b"paperdesk export\nfiles: 3\n"),
    (b"notes/readme.txt", b"internal export, do not distribute\n"),
    (b"notes/flag.txt", flag),            # <- the one that gets 'deleted'
    (b"render.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 32),
]
body, centrals, offset = b"", b"", 0
for i, (name, data) in enumerate(entries):
    body += local(name, data)
    if i != 2:                    # the flag's central directory record is gone
        centrals += central(name, data, offset)
    offset += len(local(name, data)) + 0

eocd = struct.pack("<IHHHHIIH", 0x06054b50, 0, 0, 3, 3,
                   len(centrals), len(body), 0)
blob = body + centrals + eocd
out = pathlib.Path(__file__).resolve().parent.parent / "dist" / "export.zip"
out.write_bytes(blob)
print("wrote", out, len(blob), "bytes; 3 files listed, 4 local headers")
