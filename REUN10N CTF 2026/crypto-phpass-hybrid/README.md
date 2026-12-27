# WordPress Editor

**Category:** crypto · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A WordPress user table lifted from a small site. One editor account, hash

## What you get

| file | notes |
|------|-------|
| `dist/wp_users.txt` | one WordPress password hash (`$P$`, phpass) |
| `dist/words.txt` | the top 5000 entries of the rockyou list |

## Objective

Crack the password. The answer goes in the usual wrapper:

```
rectf26{<password>}
```

## Notes

* No guessing: the password is a word plus one punctuation character from
  `! @ # $`.
* phpass is a salted MD5 chain — several thousand MD5s per guess. Read the
  iteration count out of the hash itself before choosing a strategy.
* The suffix set is small, so this is a mask attack on the end of a wordlist.

## Tools

hashcat and John the Ripper both handle this format; either is fine. The
handout ships only a wordlist extract — if you have the full rockyou list, it
works too, and the intended candidate is inside the extract.
