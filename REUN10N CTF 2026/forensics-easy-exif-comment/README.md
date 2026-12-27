# Loading Bay

**Category:** forensics · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> An interior photo, GPS stripped "for privacy". Look closer at what else a
> camera writes into the file.

## What you get

| file | notes |
|------|-------|
| `dist/loading-bay.jpg` | the photo |

## Objective

Recover the flag from the photo's metadata.

## Notes

* No guessing: JPEG is a sequence of segments, and metadata is one of them.
* GPS is the tag people remember to remove. There are others.
* The value you want is not plain text — but its encoding is a standard one
  you have already seen in the web challenges.
