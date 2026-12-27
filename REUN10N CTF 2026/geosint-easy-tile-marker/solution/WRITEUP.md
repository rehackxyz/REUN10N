# Graticule — solution

```
rectf26{78.2232_N_15.6267_E}
```

## 1. Measure the marker

```python
xs = ys = n = 0
for i, (r, g, b) in enumerate(pixels):
    if r > 150 and g < 90 and b < 90:
        xs += i % W; ys += i // W; n += 1
cx, cy = xs / n, ys / n
```

240 pixels, centroid `(419.0, 336.0)` in an 800×600 image.

## 2. Pixel to normalised Mercator

The sidecar gives the box and the projection (EPSG:3857, normalised to [0,1]):

```
x = (lon + 180) / 360
y = 0.5 - ln((1 + sin lat) / (1 - sin lat)) / (4 pi)
```

Compute `x0,y0` for the top-left corner and `x1,y1` for the bottom-right, then
interpolate linearly *in Mercator space*:

```
mx = x0 + (cx / W) * (x1 - x0)
my = y0 + (cy / H) * (y1 - y0)
```

## 3. Invert it

```
lat = atan(sinh(pi - 2 pi my)) in degrees
lon = 360 mx - 180
```

```
[*] inverse Mercator -> 78.22321, 15.62666
rectf26{78.2232_N_15.6267_E}
```

The interesting detail is that interpolating latitude *linearly* looks almost
right on a small extract like this (1 m here) and is badly wrong on a wide one
or at high latitude, because Mercator stretches latitude without limit towards
the poles. Linear interpolation is the trap; the projection is the fix.

## 4. Why this is real geosint work

Screenshots, tiles and printouts never carry coordinates in their pixels; they
carry *geometry*, and turning that back into degrees needs the box and the
projection. Every mapping tool exports both, and every measurement task —
distances, bearings, "which building is that" — starts here.

## 5. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* EPSG:3857 / Web Mercator formulas (EPSG Guidance Note 7-2):
  <https://epsg.io/3857>
* OpenStreetMap wiki, *Slippy map tile numbers* and Mercator maths:
  <https://wiki.openstreetmap.org/wiki/Slippy_map_tilenames>
* Snyder, *Map Projections: A Working Manual* (USGS PP 1395):
  <https://pubs.usgs.gov/pp/1395/report.pdf>
* Bellingcat, *Geolocation* resources (measurement-first method):
  <https://www.bellingcat.com/category/resources/>
