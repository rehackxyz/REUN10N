# Transit Keys

**Category:** crypto · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> `n`, `e` and `c` from a captured key exchange. 2048-bit modulus, so factoring
> is out of the question.

## What you get

| file | notes |
|------|-------|
| `dist/params.txt` | n, e, c |

## Objective

Recover the plaintext.

## Notes

* No guessing: look at `e` first. It is not 65537.
* Think about the size of the message relative to the modulus, and what
  `mod n` does when the plaintext is small.
* You do not need to factor anything. You do not even need the private key.
