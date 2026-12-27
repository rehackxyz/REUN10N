# Five Thousand Rounds

**Category:** crypto · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> An ops account from a Linux bastion host: one sha512crypt line with 5000

## What you get

| file | notes |
|------|-------|
| `dist/passwd.txt` | one shadow entry, sha512crypt with 5000 rounds |
| `dist/words.txt` | the top 5000 entries of the rockyou list |

## Objective

Crack the password. The answer goes in the usual wrapper:

```
rectf26{<password>}
```

## Notes

* No guessing: the password is one unmodified word from the list. There is
  no mangling to discover.
* The difficulty is the key derivation. Time a single guess before you commit
  to a strategy, and then decide how much of the list you can afford.
* This is the challenge where "use a GPU" is the wrong instinct: the point is
  what the cost factor does to a CPU-only attacker.

## Tools

hashcat and John the Ripper both handle this format; either is fine. The
handout ships only a wordlist extract — if you have the full rockyou list, it
works too, and the intended candidate is inside the extract.
