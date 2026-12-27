# Export

**Category:** forensics · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> An export archive. Your zip tool says it contains three files. The person who
> made it says it contained four.

## What you get

| file | notes |
|------|-------|
| `dist/export.zip` | the archive |

## Objective

Recover the missing file, and the flag inside it.

## Notes

* No guessing: a zip stores its index separately from its file data, and the
  two can disagree.
* `unzip -l` reads one of them. Look at the other.
* Signatures in file formats are just byte patterns — a scanner that looks for
  them will find more than a reader that trusts the index.
