#!/usr/bin/env python3
"""Solution for forensics-easy-exif-comment ("Loading Bay").

JPEG is a stream of segments: `FF xx` markers, then a length, then data. EXIF
lives in an APP1 segment whose payload is `Exif\\0\\0` followed by a TIFF
structure: a byte-order mark, an offset to IFD0, and a table of entries.

Tag 0x9286 is UserComment. Its value usually starts with an 8-byte character
code (`ASCII\\0\\0\\0`), and here the rest is base64 of the flag.

The same tag is what `exiftool -UserComment` prints — a real investigator's
first move on a photo — and it is the tag people forget when they "strip
metadata" by only clearing GPS.

Usage:  python3 solution/solve.py [--jpeg dist/loading-bay.jpg]
"""
import argparse, base64, pathlib, re, struct, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jpeg", default=str(ROOT / "dist" / "loading-bay.jpg"))
    a = ap.parse_args()
    data = pathlib.Path(a.jpeg).read_bytes()
    assert data[:2] == b"\xff\xd8", "not a JPEG"

    i = 2
    while i < len(data) - 4:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0xD9):
            i += 2
            continue
        (seglen,) = struct.unpack(">H", data[i + 2:i + 4])
        seg = data[i + 4:i + 2 + seglen]
        if marker == 0xE1 and seg.startswith(b"Exif\x00\x00"):
            tiff = seg[6:]
            bo = "<" if tiff[:2] == b"II" else ">"
            (ifd_off,) = struct.unpack(bo + "I", tiff[4:8])
            (n,) = struct.unpack(bo + "H", tiff[ifd_off:ifd_off + 2])
            print(f"[*] EXIF APP1, byte order {'LE' if bo == '<' else 'BE'}, {n} IFD0 entr(ies)")
            for k in range(n):
                e = tiff[ifd_off + 2 + 12 * k: ifd_off + 14 + 12 * k]
                tag, typ, cnt = struct.unpack(bo + "HHI", e[:8])
                val = e[8:12] if cnt <= 4 else tiff[struct.unpack(bo + "I", e[8:12])[0]:][:cnt]
                print(f"    tag {tag:#06x} type {typ} count {cnt}")
                if tag == 0x9286:
                    body = val[8:] if val[:8] in (b"ASCII\x00\x00\x00", b"UNICODE\x00") else val
                    text = base64.b64decode(body, validate=True).decode()
                    print(f"    UserComment -> {text}")
                    m = FLAG_RE.search(text)
                    if m:
                        print(m.group(0)); print(m.group(0)); return 0
            break
        i += 2 + seglen
    print("[-] no UserComment flag")
    return 1


if __name__ == "__main__":
    sys.exit(main())
