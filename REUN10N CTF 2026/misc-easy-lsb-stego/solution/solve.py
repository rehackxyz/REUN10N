#!/usr/bin/env python3
"""Solution for misc-easy-lsb-stego ("Poster").

Least-significant-bit steganography: the low bit of a colour channel changes
the pixel by 1/255, which no eye can see, and the noise of a photo or poster
hides it completely.

The payload here is length-prefixed (4-byte big-endian length, then the bytes),
which is the standard way to know where the message ends without guessing — and
one bit per pixel in the red channel, so extraction is just "read the low bit".

The solver checks both the "one bit per pixel in R" and "three bits per pixel
in RGB" conventions, because either is a reasonable guess about how it was
hidden; the length prefix tells you immediately which one is right.

Usage:  python3 solution/solve.py [--png dist/poster.png]
"""
import argparse
import pathlib
import re
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(rb"rectf26\{[^}]+\}")


def extract(bits: str) -> bytes:
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        out.append(int(bits[i:i + 8], 2))
    return bytes(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--png", default=str(ROOT / "dist" / "poster.png"))
    a = ap.parse_args()
    from PIL import Image

    img = Image.open(a.png).convert("RGB")
    raw = img.tobytes()
    px = [(raw[i], raw[i + 1], raw[i + 2]) for i in range(0, len(raw), 3)]
    print(f"[*] {img.width}x{img.height} = {len(px)} pixels")

    schemes = {
        "1 bit/pixel in R": "".join(str(r & 1) for r, g, b in px),
        "3 bits/pixel in RGB": "".join(f"{r & 1}{g & 1}{b & 1}" for r, g, b in px),
    }
    for name, bits in schemes.items():
        raw = extract(bits)
        if len(raw) < 4:
            continue
        (n,) = struct.unpack(">I", raw[:4])
        if not (0 < n < len(raw) - 4):
            print(f"[*] {name}: no plausible length prefix")
            continue
        msg = raw[4:4 + n]
        print(f"[*] {name}: length prefix {n}, message {msg!r}")
        m = FLAG_RE.search(msg)
        if m:
            print(m.group(0).decode())
            print(m.group(0).decode())
            return 0
    print("[-] no flag")
    return 1


if __name__ == "__main__":
    sys.exit(main())
