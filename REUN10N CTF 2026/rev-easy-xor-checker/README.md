# Licence Checker

**Category:** rev · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> `paperdesk licence checker 1.0` asks for a licence key. It has been given a
> key that is "not stored in plain text". The vendor thinks that is enough.

## What you get

| file | notes |
|------|-------|
| `dist/checker` | the binary, not stripped |

```bash
chmod +x dist/checker && ./dist/checker
```

## Objective

Recover a key the checker accepts. It prints the flag when you get it right.

## Notes

* No guessing: `strings` is a fine first move, and its failure is informative.
* The binary is not stripped, so the function names are still there. Start from
  `main` rather than from the entry point.
* The comparison is not against a constant you can read directly — but it is
  also not doing anything you cannot undo by hand once you see the loop.
