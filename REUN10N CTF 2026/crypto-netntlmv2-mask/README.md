# Rogue Share

**Category:** crypto · **Difficulty:** medium · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A backup service account authenticated to a rogue SMB share. The capture is

## What you get

| file | notes |
|------|-------|
| `dist/capture.txt` | one NetNTLMv2 exchange, hashcat `-m 5600` format |
| `dist/words.txt` | the top 5000 entries of the rockyou list |

## Objective

Crack the password. The answer goes in the usual wrapper:

```
rectf26{<password>}
```

## Notes

* No guessing: the password is stated to be a word plus a four-digit year
  between 1970 and 2005.
* You cannot look a NetNTLMv2 response up anywhere — the server's challenge is
  mixed into it, so every candidate has to be recomputed from scratch.
* That recomputation is a chain: MD4 for the NT hash, then two HMAC-MD5s.

## Tools

hashcat and John the Ripper both handle this format; either is fine. The
handout ships only a wordlist extract — if you have the full rockyou list, it
works too, and the intended candidate is inside the extract.
