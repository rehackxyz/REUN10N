# Graticule

**Category:** geosint · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A map extract with a red mark on it. The export also produced a small JSON
> file describing the box and the projection.

## What you get

| file | notes |
|------|-------|
| `dist/tile.png` | the raster |
| `dist/tile.json` | bounding box, projection, answer format |

## Objective

Find the coordinates of the mark.

## Notes

* No guessing: the sidecar tells you the box and how the image was projected.
* Pixel → fraction of the image → position inside the box → degrees. The third
  step is where map projections stop being linear.
* The marker is a solid disc; its centre is the answer, so average the marked
  pixels rather than eyeballing one.
