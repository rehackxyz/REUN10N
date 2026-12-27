#!/usr/bin/env python3
"""Solution for geosint-printout ("Sheet 7").

The handout is a printed field-survey sheet, scanned at a slight skew, with a
blue benchmark mark (BM-7) and a red drop mark. The notes give the benchmark's
real coordinates, the projection (EPSG:3857 at zoom 17) and the skew.

So the answer is measurement plus projection maths:

  1. find the two marks in the scan (they are the only saturated blue / red
     pixels on a sheet that is otherwise ink and paper);
  2. undo the scanner skew about the sheet centre;
  3. convert both marks to Web Mercator world pixels at zoom 17;
  4. add the pixel delta to the benchmark's world position and invert the
     projection.

The 4-decimal answer is about 11 m, and the sheet is ~0.79 m/px, so a
sub-pixel centroid is plenty.

Usage:  python3 solution/solve.py [--sheet dist/printout.png] [--notes dist/notes.txt]
"""
import argparse
import math
import pathlib
import re
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
TILE = 256


def read_notes(path: pathlib.Path) -> dict:
    text = path.read_text()
    zoom = int(re.search(r"zoom\s+(\d+)", text).group(1))
    bench = re.search(r"BM-7 \(blue\)\s+([\d.]+)\s*N\s+([\d.]+)\s*E", text)
    skew = re.search(r"scanner skew\s+([\d.]+)\s*degrees\s+(\w+)", text)
    return {
        "zoom": zoom,
        "bench": (float(bench.group(1)), float(bench.group(2))),
        "skew": float(skew.group(1)),
        "skew_dir": skew.group(2).lower(),
    }


def centroid(arr, rgb, tol=70):
    mask = ((abs(arr[:, :, 0] - rgb[0]) < tol)
            & (abs(arr[:, :, 1] - rgb[1]) < tol)
            & (abs(arr[:, :, 2] - rgb[2]) < tol))
    ys, xs = np.nonzero(mask)
    if len(xs) < 50:
        raise SystemExit(f"mark {rgb} not found ({len(xs)} px)")
    return float(xs.mean()), float(ys.mean())


def unskew(p, centre, degrees, direction):
    """Undo a scanned skew: rotate the measured point back about the centre."""
    a = math.radians(degrees) * (1 if direction == "clockwise" else -1)
    dx, dy = p[0] - centre[0], p[1] - centre[1]
    # screen coordinates: x right, y down. A clockwise paper rotation is
    #   (x, y) -> (x cos a - y sin a, x sin a + y cos a)
    # so undoing it is the same matrix with -a.
    x = dx * math.cos(a) + dy * math.sin(a)
    y = -dx * math.sin(a) + dy * math.cos(a)
    return centre[0] + x, centre[1] + y


def to_world(lat, lon, world):
    x = (lon + 180.0) / 360.0 * world
    s = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * world
    return x, y


def to_lonlat(x, y, world):
    lon = x / world * 360.0 - 180.0
    n = math.pi * (1 - 2 * y / world)
    lat = math.degrees(math.atan(math.sinh(n)))
    return lat, lon


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default=str(ROOT / "dist" / "printout.png"))
    ap.add_argument("--notes", default=str(ROOT / "dist" / "notes.txt"))
    args = ap.parse_args()

    notes = read_notes(pathlib.Path(args.notes))
    zoom = notes["zoom"]
    world = TILE * (2 ** zoom)
    print(f"[*] zoom {zoom}, world {world}px, benchmark {notes['bench'][0]:.5f}N "
          f"{notes['bench'][1]:.5f}E, skew {notes['skew']} deg {notes['skew_dir']}")

    img = Image.open(args.sheet).convert("RGB")
    arr = np.asarray(img).astype(int)
    centre = (img.width / 2.0, img.height / 2.0)

    blue = centroid(arr, (30, 90, 220))
    red = centroid(arr, (210, 30, 30))
    print(f"[*] marks in the scan: blue ({blue[0]:.2f}, {blue[1]:.2f})  "
          f"red ({red[0]:.2f}, {red[1]:.2f})")

    blue_u = unskew(blue, centre, notes["skew"], notes["skew_dir"])
    red_u = unskew(red, centre, notes["skew"], notes["skew_dir"])
    dx, dy = red_u[0] - blue_u[0], red_u[1] - blue_u[1]
    print(f"[*] after removing the skew: dx={dx:+.3f}px dy={dy:+.3f}px "
          f"({math.hypot(dx, dy) * 156543.03392 * math.cos(math.radians(notes['bench'][0])) / (2 ** zoom):.0f} m)")

    bx, by = to_world(notes["bench"][0], notes["bench"][1], world)
    lat, lon = to_lonlat(bx + dx, by + dy, world)
    print(f"[*] drop position: {lat:.6f} N  {lon:.6f} E")

    flag = f"rectf26{{{lat:.4f}_N_{lon:.4f}_E}}"
    print(flag)
    print(flag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
