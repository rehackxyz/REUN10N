# Cached Credential

**Category:** crypto · **Difficulty:** medium · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A domain controller's credential cache was pulled off a decommissioned

## What you get

| file | notes |
|------|-------|
| `dist/hashes.txt` | one cached credential, pwdump/SAM format |
| `dist/words.txt` | the top 500 entries of the rockyou list |

## Objective

Crack the password. The answer goes in the usual wrapper:

```
rectf26{<password>}
```

## Notes

* No guessing: the shape of the password is stated, and the wordlist is
  shipped.
* NTLM has no salt, so the same password is the same hash on every machine -
  that is why cached credentials are worth stealing.
* 500 words is 250,000 ordered pairs. A CPU does that in seconds; the
  interesting part is choosing the attack mode, not the hardware.

## Tools

hashcat and John the Ripper both handle this format; either is fine. The
handout ships only a wordlist extract — if you have the full rockyou list, it
works too, and the intended candidate is inside the extract.
