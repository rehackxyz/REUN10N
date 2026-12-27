#!/usr/bin/env python3
"""A map tile with a marked position, plus its bounding box."""
import json, math, pathlib
from PIL import Image, ImageDraw

MINLAT, MAXLAT = 78.2100, 78.2400
MINLON, MAXLON = 15.5900, 15.6600
W, H = 800, 600
TARGET = (78.22317, 15.62669)         # Longyearbyen, Svalbard

def merc(lat, lon):
    """Web Mercator normalised x, y in [0,1]."""
    x = (lon + 180.0) / 360.0
    s = math.sin(math.radians(lat))
    y = 0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)
    return x, y

def inv_merc(x, y):
    lon = x * 360.0 - 180.0
    n = math.pi - 2.0 * math.pi * y
    lat = math.degrees(math.atan(math.sinh(n)))
    return lat, lon

x0, y0 = merc(MAXLAT, MINLON)
x1, y1 = merc(MINLAT, MAXLON)

img = Image.new("RGB", (W, H), (244, 240, 232))
d = ImageDraw.Draw(img)
# graticule every 0.0025 deg, thicker on the half steps
lat = MINLAT
while lat <= MAXLAT + 1e-9:
    _, yy = merc(lat, MINLON)
    py = (yy - y0) / (y1 - y0) * H
    d.line([(0, py), (W, py)], fill=(210, 205, 196), width=1)
    d.text((6, py + 2), f"{lat:.4f}", fill=(120, 115, 108))
    lat = round(lat + 0.0025, 6)
lon = MINLON
while lon <= MAXLON + 1e-9:
    xx, _ = merc(MINLAT, lon)
    px = (xx - x0) / (x1 - x0) * W
    d.line([(px, 0), (px, H)], fill=(210, 205, 196), width=1)
    d.text((px + 3, H - 14), f"{lon:.4f}", fill=(120, 115, 108))
    lon = round(lon + 0.0025, 6)

tx, ty = merc(*TARGET)
px = (tx - x0) / (x1 - x0) * W
py = (ty - y0) / (y1 - y0) * H
d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=(196, 40, 40))
d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 255, 255))
d.text((20, 20), "survey extract - graticule in degrees, unlabelled projection",
       fill=(60, 58, 54))
out = pathlib.Path(__file__).resolve().parent.parent / "dist" / "tile.png"
img.save(out)

side = {
    "source": "paperdesk survey raster",
    "note": "axis-aligned extract, north up, graticule every 0.0025 deg on both axes",
    "bbox": {"minlat": MINLAT, "maxlat": MAXLAT, "minlon": MINLON, "maxlon": MAXLON},
    "projection": {"name": "web mercator (EPSG:3857), normalised to this bbox",
                   "formula": "x=(lon+180)/360, y=0.5-ln((1+sin(lat))/(1-sin(lat)))/(4*pi)"},
    "target": "centre of the red marker",
    "answer_format": "rectf26{LAT.4dp_N_LON.4dp_E}",
}
(root2 := pathlib.Path(__file__).resolve().parent.parent).joinpath("dist", "tile.json").write_text(json.dumps(side, indent=2) + "\n")
print("marker pixel", round(px, 1), round(py, 1), "target", TARGET)
print("check inverse:", inv_merc(x0 + (px / W) * (x1 - x0), y0 + (py / H) * (y1 - y0)))
