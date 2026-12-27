#!/usr/bin/env python3
"""Solution for geosint-easy-exif-gps ("Site Photo").

The photo has been through a messaging app that stripped nothing. EXIF keeps
GPS as an IFD of its own (reached from IFD0 by tag 0x8825), holding:

  * 0x0001/0x0003 — the hemisphere reference, "N"/"S" and "E"/"W" (ASCII);
  * 0x0002/0x0004 — three rationals: degrees, minutes, seconds (RATIONAL is a
    pair of 32-bit ints, numerator then denominator).

Decimal degrees = d + m/60 + s/3600, negated for S/W. The flag wants four
decimals, which is ~11 m — the same precision as the answer format.

`exiftool -GPSLatitude -GPSLongitude -n site.jpg` prints the same numbers in
one command; parsing it by hand is what happens when the tool is not available.

Usage:  python3 solution/solve.py [--jpeg dist/site.jpg]
"""
import argparse, pathlib, re, struct, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")
RATIONAL = struct.Struct("<II")


def read_ifd(tiff: bytes, bo: str, off: int):
    (n,) = struct.unpack(bo + "H", tiff[off:off + 2])
    out = {}
    for k in range(n):
        e = tiff[off + 2 + 12 * k: off + 14 + 12 * k]
        tag, typ, cnt = struct.unpack(bo + "HHI", e[:8])
        if typ == 2:                                  # ASCII, inline if <= 4
            out[tag] = e[8:8 + cnt].rstrip(b"\x00")
        elif typ == 5:                                # RATIONAL
            v = struct.unpack(bo + "I", e[8:12])[0]
            out[tag] = [RATIONAL.unpack(tiff[v + 8 * i:v + 8 + 8 * i])
                        for i in range(cnt)]
        elif typ in (3, 4):
            out[tag] = struct.unpack(bo + "I", e[8:12])[0]
    return out


def dms(pairs):
    return sum(n / d for n, d in pairs[:1]) + sum(n / d for n, d in pairs[1:2]) / 60 + \
           sum(n / d for n, d in pairs[2:3]) / 3600


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jpeg", default=str(ROOT / "dist" / "site.jpg"))
    a = ap.parse_args()
    data = pathlib.Path(a.jpeg).read_bytes()
    i = 2
    while i < len(data) - 4:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        (seglen,) = struct.unpack(">H", data[i + 2:i + 4])
        seg = data[i + 4:i + 2 + seglen]
        if marker == 0xE1 and seg.startswith(b"Exif\x00\x00"):
            tiff = seg[6:]
            bo = "<" if tiff[:2] == b"II" else ">"
            ifd0 = read_ifd(tiff, bo, struct.unpack(bo + "I", tiff[4:8])[0])
            gps_off = ifd0[0x8825]
            gps = read_ifd(tiff, bo, gps_off)
            lat, lon = dms(gps[0x0002]), dms(gps[0x0004])
            if gps[0x0001].startswith(b"S"):
                lat = -lat
            if gps[0x0003].startswith(b"W"):
                lon = -lon
            print(f"[*] GPS: {lat:.5f}, {lon:.5f}")
            flag = f"rectf26{{{abs(lat):.4f}_{gps[0x0001].decode()}_{abs(lon):.4f}_{gps[0x0003].decode()}}}"
            print(flag); print(flag)
            return 0
        i += 2 + seglen
    print("[-] no GPS IFD")
    return 1


if __name__ == "__main__":
    sys.exit(main())
