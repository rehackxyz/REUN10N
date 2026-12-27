# Site Photo

**Category:** geosint · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A photo from a site survey, published after "the location was removed".

## What you get

| file | notes |
|------|-------|
| `dist/site.jpg` | the photo |

## Objective

Work out where the camera was standing.

## Answer format

```
rectf26{<latitude to 4dp>_<N or S>_<longitude to 4dp>_<E or W>}
```

For example, 51.5 north and 0.12 west would be `rectf26{51.5000_N_0.1200_W}`.

## Notes

* No guessing, and no need to recognise the building — the file carries the
  answer itself.
* Cameras write more than pixels. Some of that metadata is numeric rather than
  a single decimal number.
* Four decimal places is about 11 metres, so the format is the precision.
