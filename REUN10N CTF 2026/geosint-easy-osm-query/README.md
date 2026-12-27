# Extract

**Category:** geosint · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A downloaded OpenStreetMap extract: 85 ways with tags and full geometry. No
> image, no street signs — just the data a map is drawn from.

## What you get

| file | notes |
|------|-------|
| `dist/area.osm.json` | Overpass-style JSON, © OpenStreetMap contributors (ODbL) |

## Objective

Find the structure described by its tags and report its centre.

## Answer format

```
rectf26{<latitude to 4dp>_<N or S>_<longitude to 4dp>_<E or W>}
```

## Notes

* No guessing: every element carries its tags and its coordinates, and the
  brief names the tags.
* A way is a list of nodes, plus a `bounds` box for convenience. "Where is it"
  means the centre of that box.
* Round only at the end, to the precision the format asks for.
