# Bundle

**Category:** misc · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A password-protected export and twelve candidate passwords. The password is in
> the list — the question is why twelve guesses is all it takes.

## What you get

| file | notes |
|------|-------|
| `dist/bundle.zip` | encrypted archive |
| `dist/candidates.txt` | candidate passwords |

## Objective

Open the archive and read the flag.

## Notes

* No guessing beyond the list: you have the candidates, you do not need a
  wordlist the size of a city.
* The archive uses the classic zip password scheme, not AES. Think about what
  that means for how much work each guess costs.
* `unzip -P <pw>` and Python's `zipfile` both accept a password; scripting it
  is a three-line loop.
