# Scan

**Category:** forensics · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A 256×256 grey grid, recovered from a terminal that was being written off.
> The picture is worthless. The file is not.

## What you get

| file | notes |
|------|-------|
| `dist/scan.png` | the image |

## Objective

Recover the flag from the file.

## Notes

* No guessing: PNG is a documented container format, not just pixels.
* Look at the file structure and at what is attached to the image as data
  rather than drawn into it.
* There are bytes at the end of the file that look like a flag. Check whether
  they are actually part of the image before you trust them.
* Every chunk carries a checksum, which is a good way to tell real structure
  from padding.
