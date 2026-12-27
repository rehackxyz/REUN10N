# Shadow Entry

**Category:** crypto · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> One line out of an /etc/shadow file, from a developer's workstation. The

## What you get

| file | notes |
|------|-------|
| `dist/passwd.txt` | one shadow-style entry, md5crypt (`$1$`) |
| `dist/words.txt` | the top 20000 entries of the rockyou list |

## Objective

Crack the password. The answer goes in the usual wrapper:

```
rectf26{<password>}
```

## Notes

* No guessing: the transformation is stated — a word from the list with one
  or two of the usual leetspeak substitutions, no suffix.
* A plain wordlist will not find it. The tool you need is a rule file, and
  every cracker ships one.
* md5crypt is 1000 rounds of MD5: cheap by modern standards, which is exactly
  why the rules attack is still the winning move here.

## Tools

hashcat and John the Ripper both handle this format; either is fine. The
handout ships only a wordlist extract — if you have the full rockyou list, it
works too, and the intended candidate is inside the extract.
