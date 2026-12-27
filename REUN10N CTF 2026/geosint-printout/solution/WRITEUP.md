# Sheet 7 — solution

```
rectf26{48.8584_N_2.2945_E}
```

## 1. Read the note

```
projection      EPSG:3857 (Web Mercator), 256 px tiles, zoom 17
scanner skew    2.3 degrees clockwise
BM-7 (blue)     48.85560 N   2.29170 E     survey benchmark
```

Three things follow immediately:

* the sheet is a **Web Mercator** print at zoom 17, so a pixel is
  `156543.03392 * cos(lat) / 2^17` metres — about 0.79 m at this latitude;
* the benchmark has known coordinates, so it is a control point: measure from
  it, not from the neat line;
* the paper was rotated on the glass, so the pixel offset between the marks has
  to be un-rotated before it means anything.

## 2. Find the marks and undo the skew

The sheet is ink on paper, so the only saturated blue and red pixels in the scan
are the two marks. Centroid them, then rotate both back about the centre of the
sheet by the stated skew:

```python
def unskew(p, centre, degrees):
    a = math.radians(degrees)          # clockwise paper rotation, y down
    dx, dy = p[0] - centre[0], p[1] - centre[1]
    return (centre[0] + dx * math.cos(a) + dy * math.sin(a),
            centre[1] - dx * math.sin(a) + dy * math.cos(a))
```

```
[*] marks in the scan: blue (700.03, 700.03)  red (974.31, 317.72)
[*] after removing the skew: dx=+259.908px dy=-396.826px (373 m)
```

373 metres between the two marks, which is plausible for a sheet this size.

## 3. Back to degrees

Add the offset, in world pixels, to the benchmark's world position and invert
the projection:

```python
def to_world(lat, lon, world):
    x = (lon + 180.0) / 360.0 * world
    s = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * world
    return x, y

def to_lonlat(x, y, world):
    lon = x / world * 360.0 - 180.0
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / world))))
    return lat, lon
```

```
[*] drop position: 48.858401 N  2.294489 E
rectf26{48.8584_N_2.2945_E}
```

That is the Eiffel Tower. The street names on the sheet (Quai Jacques Chirac,
Avenue Joseph Bouvard) are the fastest way to confirm the city before you trust
the arithmetic.

## 4. Where the precision comes from

At zoom 17 a pixel is 0.79 m, so a centroid that is good to half a pixel is
good to about 40 cm — three orders of magnitude finer than the required
0.0001° (11 m). The rounding is therefore stable: the answer sits about 5 m
from the nearest rounding boundary, and the solver lands within a metre of it
every run.

This is the whole point of the challenge: the *hard* part of geolocation is
usually identifying the place, and here the place is given away by the map —
what is being tested is the measurement discipline that turns "somewhere near
the tower" into a coordinate you could hand to a recovery team.

## 5. Reproducing

```bash
python3 src/gen_map.py            # rebuild the sheet from the OSM extract
python3 solution/solve.py         # needs pillow + numpy
```

## References

* EPSG:3857 / Web Mercator, the projection used on the sheet, and the exact
  forward/inverse formulas:
  <https://epsg.io/3857> and <https://wiki.openstreetmap.org/wiki/Slippy_map_tilenames>
* OpenStreetMap, the map data on the sheet (© OpenStreetMap contributors,
  ODbL): <https://www.openstreetmap.org/copyright>
* OpenStreetMap wiki, *Zoom levels* — what one pixel means at each zoom:
  <https://wiki.openstreetmap.org/wiki/Zoom_levels>
* Bellingcat, *A Beginner's Guide to Geolocating Photos and Videos* — the
  discipline this challenge is modelled on: identify, then measure against a
  control point. <https://www.bellingcat.com/resources/2021/11/09/a-beginners-guide-to-geolocation/>
* OWASP / SANS material on geolocation accuracy and map projections in
  investigations:
  <https://www.sans.org/blog/geolocation-osint-techniques/>
