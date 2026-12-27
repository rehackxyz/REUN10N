# Key Exchange

**Category:** crypto · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> `p`, `g`, both public values, and the encrypted message. The maths is
> standard Diffie-Hellman.

## What you get

| file | notes |
|------|-------|
| `dist/handshake.txt` | p, g, A, B, ciphertext, and how the keystream is built |

## Objective

Recover the message.

## Notes

* No guessing: Diffie-Hellman's security assumption is the discrete logarithm
  problem, and its difficulty depends entirely on the size of the group.
* Look at `p`. Count the bits.
* You do not need to brute-force a 40-bit exponent one value at a time — there
  is a square-root algorithm, and the handout tells you how the key is derived
  once you have the secret.
