#!/usr/bin/env python3
"""Solution for forensics-easy-png-trailer ("Scan").

A PNG is a signature followed by length-prefixed, CRC-checked chunks. Tools
show you the pixels; the chunks are where metadata lives, and `tEXt` chunks are
free-form key/value pairs that survive most image pipelines.

The handout also has bytes *after* the IEND chunk that look like a flag. They
are a decoy: everything after IEND is not part of the image, and a careful
examiner checks the chunk CRCs and the structure rather than grepping.

Usage:  python3 solution/solve.py [--png dist/scan.png]
"""
import argparse, base64, pathlib, re, struct, sys, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--png", default=str(ROOT / "dist" / "scan.png"))
    a = ap.parse_args()
    blob = pathlib.Path(a.png).read_bytes()
    assert blob[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"

    off, chunks = 8, 0
    while off + 8 <= len(blob):
        (length,) = struct.unpack(">I", blob[off:off + 4])
        kind = blob[off + 4:off + 8]
        data = blob[off + 8:off + 8 + length]
        crc = struct.unpack(">I", blob[off + 8 + length:off + 12 + length])[0]
        ok = crc == (zlib.crc32(kind + data) & 0xffffffff)
        print(f"[*] {kind.decode('latin-1')} {length} bytes, crc {'ok' if ok else 'BAD'}")
        if kind == b"tEXt":
            k, _, v = data.partition(b"\x00")
            try:
                print(f"    {k.decode()}: {v.decode()}")
            except UnicodeDecodeError:
                print(f"    {k.decode()}: <binary, {len(v)} bytes>")
            if k == b"Comment":
                try:
                    text = base64.b64decode(v, validate=True).decode()
                    print(f"    decoded: {text}")
                    m = FLAG_RE.search(text)
                    if m:
                        print("[*] (note: bytes after IEND are a decoy)")
                        print(m.group(0)); print(m.group(0)); return 0
                except Exception:
                    pass
        off += 12 + length
        chunks += 1
        if kind == b"IEND":
            print(f"[*] image ends at {off}, file is {len(blob)} bytes: "
                  f"{len(blob) - off} trailing bytes")
            break
    print("[-] no flag in the chunks")
    return 1


if __name__ == "__main__":
    sys.exit(main())
