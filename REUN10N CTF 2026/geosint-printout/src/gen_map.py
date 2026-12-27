#!/usr/bin/env python3
"""Builds the geosint-printout handout.

  dist/printout.png   a printed field-survey map sheet, scanned with a slight
                      skew, with a blue benchmark mark and a red target mark
  dist/notes.txt      what the analyst wrote down about the print

The geometry is real OpenStreetMap data (OSM extract committed in src/, ODbL),
projected with the Web Mercator formulas, so a player can cross-check the area
against any real map. The answer is pure measurement: benchmark coordinates,
pixel distance to the red mark, and the projection back to degrees.

Run from the challenge root:  python3 src/gen_map.py
"""
import json
import math
import pathlib

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SRC = ROOT / "src"

PAGE = 1500          # drawn page, slightly larger than the delivered scan
SIZE = 1400          # delivered crop
ZOOM = 17
TILE = 256
WORLD = TILE * (2 ** ZOOM)

# the two marks, in real coordinates
BENCH = (48.85560, 2.29170)        # blue: a survey benchmark, printed in the notes
TARGET = (48.85840, 2.29450)       # red: the Eiffel Tower, what the analyst wanted
SKEW_DEG = 2.3                     # clockwise, from the scanner

FLAG_LAT = 48.8584
FLAG_LON = 2.2945


def lonlat_to_world(lat, lon):
    x = (lon + 180.0) / 360.0 * WORLD
    s = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * WORLD
    return x, y


def world_to_lonlat(x, y):
    lon = x / WORLD * 360.0 - 180.0
    n = math.pi * (1 - 2 * y / WORLD)
    lat = math.degrees(math.atan(math.sinh(n)))
    return lat, lon


def measure_marks(img):
    """Find the two dots in the final scan and report the skew it actually shows."""
    import numpy as np
    arr = np.asarray(img).astype(int)

    def centroid(rgb, tol=60):
        mask = (abs(arr[:, :, 0] - rgb[0]) < tol) & (abs(arr[:, :, 1] - rgb[1]) < tol) \
               & (abs(arr[:, :, 2] - rgb[2]) < tol)
        ys, xs = np.nonzero(mask)
        return float(xs.mean()), float(ys.mean())

    bx, by = centroid((30, 90, 220))
    tx, ty = centroid((210, 30, 30))
    angle = math.degrees(math.atan2(-(ty - by), tx - bx)) - math.degrees(
        math.atan2(-(TARGET_PX[1] - BENCH_PX[1]), TARGET_PX[0] - BENCH_PX[0]))
    print(f"[*] measured marks: blue ({bx:.2f}, {by:.2f})  red ({tx:.2f}, {ty:.2f})")
    print(f"[*] content appears rotated {angle:+.3f} deg (screen coords, y down)")
    return bx, by, tx, ty


def main() -> int:
    DIST.mkdir(parents=True, exist_ok=True)
    osm = json.loads((SRC / "osm-extract.json").read_text())

    global BENCH_PX, TARGET_PX
    bx, by = lonlat_to_world(*BENCH)
    ox, oy = bx - PAGE / 2, by - PAGE / 2          # top-left of the drawn page, world px

    def px(lat, lon):
        x, y = lonlat_to_world(lat, lon)
        return x - ox, y - oy

    paper = (238, 232, 218)
    img = Image.new("RGB", (PAGE, PAGE), paper)
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=14)
    small = ImageFont.load_default(size=11)

    # --- graticule, drawn under the map
    lat0, lon0 = world_to_lonlat(ox, oy)
    lat1, lon1 = world_to_lonlat(ox + PAGE, oy + PAGE)
    step = 0.001
    g = (205, 196, 178)
    la = math.floor(lat1 / step) * step
    while la < lat0:
        _, yy = px(la, lon0)
        d.line([(0, yy), (PAGE, yy)], fill=g, width=1)
        d.text((70, yy - 14), f"{la:.3f}N", fill=(150, 140, 120), font=small)
        la += step
    lo = math.floor(lon0 / step) * step
    while lo < lon1:
        xx, _ = px(lat0, lo)
        d.line([(xx, 0), (xx, PAGE)], fill=g, width=1)
        d.text((xx + 3, 70), f"{lo:.3f}E", fill=(150, 140, 120), font=small)
        lo += step

    # --- real OSM geometry
    for el in osm["elements"]:
        geom = el.get("geometry")
        if not geom or len(geom) < 2:
            continue
        pts = [px(p["lat"], p["lon"]) for p in geom]
        tags = el.get("tags", {})
        if "building" in tags:
            if len(pts) >= 3:
                d.polygon(pts, fill=(206, 199, 186), outline=(132, 124, 110))
        elif "highway" in tags:
            kind = tags["highway"]
            major = kind in ("primary", "secondary", "trunk")
            width = 5 if major else 3
            d.line(pts, fill=(246, 241, 224), width=width + 1)
            d.line(pts, fill=(96, 90, 78) if major else (128, 122, 108), width=width - 1)
            name = tags.get("name")
            if name and len(pts) > 6:
                mid = pts[len(pts) // 2]
                d.text((mid[0] + 3, mid[1] - 12), name, fill=(60, 56, 48), font=small)

    # --- marks
    bxp, byp = px(*BENCH)
    txp, typ = px(*TARGET)
    d.ellipse([bxp - 9, byp - 9, bxp + 9, byp + 9], fill=(30, 90, 220), outline=(10, 40, 120))
    d.text((bxp + 12, byp - 8), "BM-7", fill=(40, 36, 30), font=font)
    d.ellipse([txp - 9, typ - 9, txp + 9, typ + 9], fill=(210, 30, 30), outline=(120, 0, 0))
    d.text((txp + 12, typ - 8), "DROP", fill=(40, 36, 30), font=font)
    BENCH_PX = (bxp, byp)
    TARGET_PX = (txp, typ)

    # --- sheet furniture
    d.rectangle([40, 40, PAGE - 41, PAGE - 41], outline=(90, 84, 70), width=2)
    d.text((70, PAGE - 160), "COLDSTORE FIELD SURVEY / SHEET 7 / PRINTED 2026-11-04",
           fill=(60, 56, 48), font=font)
    d.text((70, PAGE - 136), f"EPSG:3857  zoom {ZOOM}  {TILE}px tiles  "
                             f"scale ~{156543.03392 * math.cos(math.radians(BENCH[0])) / (2 ** ZOOM):.3f} m/px",
           fill=(60, 56, 48), font=small)
    d.text((70, PAGE - 118), "benchmark BM-7 in blue, surveyor's drop mark in red",
           fill=(60, 56, 48), font=small)

    img = img.rotate(-SKEW_DEG, resample=Image.BICUBIC, fillcolor=paper)
    left = (PAGE - SIZE) // 2
    img = img.crop((left, left, left + SIZE, left + SIZE))
    img.save(DIST / "printout.png", optimize=True)

    measure_marks(img)

    notes = f"""COLDSTORE FIELD SURVEY — SHEET 7
================================

Recovered from the survey laptop, printed on site, scanned by the office.

  projection      EPSG:3857 (Web Mercator), 256 px tiles, zoom {ZOOM}
  sheet            {SIZE} x {SIZE} px before the scanner touched it
  scanner skew    {SKEW_DEG} degrees clockwise (paper was not square on the glass)

  BM-7 (blue)     {BENCH[0]:.5f} N   {BENCH[1]:.5f} E     survey benchmark
  DROP (red)      the mark we need to hand over to the recovery team

The print is the only record of the drop point. Work it out from BM-7.

Report the drop coordinates to 4 decimal places, as
    rectf26{{<lat>_N_<lon>_E}}
"""
    (DIST / "notes.txt").write_text(notes)
    print(f"[+] sheet written: {SIZE}px, zoom {ZOOM}, skew {SKEW_DEG} deg")
    print(f"[+] benchmark {BENCH} -> pixel ({bxp:.2f}, {byp:.2f})")
    print(f"[+] target    {TARGET} -> pixel ({txp:.2f}, {typ:.2f})")
    print(f"[+] delta px = ({txp - bxp:.2f}, {typ - byp:.2f})")
    print(f"[+] answer: rectf26{{{FLAG_LAT}_N_{FLAG_LON}_E}}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
