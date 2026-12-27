#!/usr/bin/env python3
"""Solution for geosint-easy-tile-marker ("Graticule").

The sidecar gives the bounding box and the projection, so this is measurement
rather than recognition:

  1. find the marker's centre in pixels (colour centroid of the red disc);
  2. map that pixel back into the tile's normalised Mercator range;
  3. invert Web Mercator to degrees.

The catch is step 3: latitude is *not* linear in a Mercator image. The vertical
axis is `y = 0.5 - ln((1+sin lat)/(1-sin lat)) / 4pi`, so a straight-line
interpolation between the bbox corners gives an answer that is wrong by metres
near the top of the sheet and by much more at high latitudes.

Usage:  python3 solution/solve.py [--png dist/tile.png] [--sidecar dist/tile.json]
"""
import argparse, json, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


def merc(lat, lon):
    x = (lon + 180.0) / 360.0
    s = math.sin(math.radians(lat))
    y = 0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)
    return x, y


def inv_merc(x, y):
    lon = x * 360.0 - 180.0
    n = math.pi - 2.0 * math.pi * y
    return math.degrees(math.atan(math.sinh(n))), lon


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--png", default=str(ROOT / "dist" / "tile.png"))
    ap.add_argument("--sidecar", default=str(ROOT / "dist" / "tile.json"))
    a = ap.parse_args()
    from PIL import Image

    side = json.loads(pathlib.Path(a.sidecar).read_text())
    bb = side["bbox"]
    img = Image.open(a.png).convert("RGB")
    W, H = img.size
    # tobytes() gives the packed RGB stream without the deprecated getdata()
    raw = img.tobytes()

    xs, ys, n = 0, 0, 0
    for i in range(0, len(raw), 3):
        r, g, b = raw[i], raw[i + 1], raw[i + 2]
        if r > 150 and g < 90 and b < 90:          # the red disc only
            pix = i // 3
            xs += pix % W; ys += pix // W; n += 1
    if not n:
        print("[-] marker not found")
        return 1
    cx, cy = xs / n, ys / n
    print(f"[*] marker centroid at pixel ({cx:.1f}, {cy:.1f}) of {W}x{H}, {n} px")

    x0, y0 = merc(bb["maxlat"], bb["minlon"])
    x1, y1 = merc(bb["minlat"], bb["maxlon"])
    mnx = x0 + (cx / W) * (x1 - x0)
    mny = y0 + (cy / H) * (y1 - y0)
    lat, lon = inv_merc(mnx, mny)
    print(f"[*] inverse Mercator -> {lat:.5f}, {lon:.5f}")

    # a straight lat interpolation between the corners is the tempting wrong
    # answer; over this small extract it is only centimetres off, which is
    # exactly why it survives casual checking and fails on a wider sheet
    naive_lat = bb["maxlat"] + (cy / H) * (bb["minlat"] - bb["maxlat"])
    print(f"[*] linear lat interpolation: {naive_lat:.5f} "
          f"({abs(naive_lat - lat) * 111000:.1f} m off here; the error grows with "
          f"latitude and with the height of the extract)")

    flag = f"rectf26{{{lat:.4f}_N_{lon:.4f}_E}}"
    print(flag); print(flag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
