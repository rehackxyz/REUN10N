#!/usr/bin/env python3
"""Solution for forensics-easy-zip-deleted ("Export").

A zip says what it contains twice: once in a local header in front of each
file's data, and once in a central directory at the end. Tools and the OS read
the central directory, because it is fast to seek.

"Deleting" a file by removing its central directory record leaves the local
header and the compressed data in place, and nothing in a normal listing shows
it. This solver walks the bytes looking for `PK\\x03\\x04` signatures and
decompresses every entry it finds, including the ones the archive does not admit
to.

Usage:  python3 solution/solve.py [--zip dist/export.zip]
"""
import argparse
import pathlib
import re
import struct
import sys
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(rb"rectf26\{[^}]+\}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=str(ROOT / "dist" / "export.zip"))
    a = ap.parse_args()
    blob = pathlib.Path(a.zip).read_bytes()

    listed, off = set(), 0
    while True:
        p = blob.find(b"PK\x01\x02", off)
        if p < 0:
            break
        (nlen,) = struct.unpack("<H", blob[p + 28:p + 30])
        listed.add(blob[p + 46:p + 46 + nlen])
        off = p + 4
    print(f"[*] central directory lists {len(listed)} entries: "
          f"{sorted(x.decode('latin-1') for x in listed)}")

    found = 0
    off = 0
    while True:
        p = blob.find(b"PK\x03\x04", off)
        if p < 0:
            break
        off = p + 4
        # sig(4) ver(2) flags(2) method(2) time(2) date(2) crc(4) csize(4)
        # usize(4) nlen(2) elen(2)
        (_, _, method, _, _, crc, csize, usize, nlen, elen) = struct.unpack(
            "<HHHHHIIIHH", blob[p + 4:p + 30])
        name = blob[p + 30:p + 30 + nlen]
        data = blob[p + 30 + nlen + elen:p + 30 + nlen + elen + csize]
        try:
            raw = zlib.decompress(data, -15) if method == 8 else data
        except zlib.error:
            continue
        hidden = "" if name in listed else "   <- not in the central directory"
        print(f"[*] local header: {name.decode('latin-1')} ({usize} bytes){hidden}")
        found += 1
        m = FLAG_RE.search(raw)
        if m:
            print(f"    {raw.decode('latin-1').strip()}")
            print(m.group(0).decode())
            print(m.group(0).decode())
            return 0
    print(f"[-] scanned {found} local headers, no flag")
    return 1


if __name__ == "__main__":
    sys.exit(main())
