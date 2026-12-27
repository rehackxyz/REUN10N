# Poster

**Category:** misc · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A 160×120 poster that is supposed to be a textured background. Nothing in it
> is visible.

## What you get

| file | notes |
|------|-------|
| `dist/poster.png` | the image |

## Objective

Recover the hidden message.

## Notes

* No guessing: the trick is in the *last bit* of each colour value. Changing it
  moves a pixel by one step out of 255, which nobody can see.
* A message needs to say where it ends. Look for a length before the text.
* If one bit per pixel gives you nothing readable, try more bits per pixel —
  but check that the length you decode is plausible before trusting it.
