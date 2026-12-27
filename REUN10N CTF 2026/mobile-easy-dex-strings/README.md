# Three Pieces

**Category:** mobile · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> The licence is not stored as one string. It is joined from several pieces
> when the app starts.

## What you get

| file | notes |
|------|-------|
| `dist/paperdesk-dexstrings.apk` | the application package |

## Objective

Recover the licence, which is the flag.

## Notes

* No guessing: the code is compiled, but the *text* it uses is not hidden.
  Android's code format keeps every string literal in a table.
* You can read that table without a device and without a decompiler.
* The pieces announce how they fit together. Check their names before you
  assume their order.
