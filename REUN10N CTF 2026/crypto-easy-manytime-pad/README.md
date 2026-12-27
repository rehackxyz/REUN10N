# Transit Log

**Category:** crypto · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Six messages, all XORed with the same pad. One of them is quoted in the
> handout. The vendor says reuse never happened.

## What you get

| file | notes |
|------|-------|
| `dist/messages.txt` | six base64 ciphertexts, one known plaintext |

## Objective

Recover the flag, which is one of the six messages.

## Notes

* No guessing: try XORing two ciphertexts together and think about what
  happens to the key.
* A known plaintext of length L gives you L bytes of keystream. That is enough
  to read anything of length ≤ L.
* The messages are all longer than the flag.
