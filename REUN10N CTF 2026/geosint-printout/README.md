# Sheet 7

**Category:** geosint · **Difficulty:** medium · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A survey team printed one sheet of a map extract in the field, marked a
> benchmark and a drop point on it, and scanned the paper when they got back.
> The print is the only record of the drop.

## What you get

| file | notes |
|------|-------|
| `dist/printout.png` | the scanned sheet: blue benchmark **BM-7**, red **DROP** mark |
| `dist/notes.txt` | projection, zoom, the benchmark's coordinates, and the scanner skew |

## Objective

Work out the drop mark's coordinates. Submit them to four decimal places:

```
rectf26{<lat>_N_<lon>_E}
```

## Notes

* No guessing: the notes state the projection, the zoom level, the benchmark
  coordinates and the fact that the scan is skewed. Everything else is on the
  sheet.
* Four decimal places is about 11 metres, and the sheet is sub-metre per pixel,
  so this is a measurement problem, not an estimate.
* The extract is real open map data. If you want to confirm which city you are
  looking at before you start measuring, the street names will tell you.
