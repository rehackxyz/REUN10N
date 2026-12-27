# Cost Centre

**Category:** crypto · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Three accounts from a decommissioned build host. All three are bcrypt — but
> the cost factors are not the same, because they were set years apart and
> nobody re-hashed the old ones.

## What you get

| file | notes |
|------|-------|
| `dist/shadow.txt` | three shadow entries, bcrypt |
| `dist/words.txt` | the top 500 entries of the rockyou list |

## Objective

Crack the account that has a dictionary password. The answer is that password:

```
rectf26{<password>}
```

## Notes

* No guessing: at least one of the three is a word from the shipped list.
* bcrypt puts its cost factor in the hash string. Read all three before you
  start, and decide the order you are going to attack them in.
* The three costs differ by 64x. That is the whole challenge: the budget is per
  hash, not per dump.
* One of these accounts would take over an hour on this wordlist at the highest
  cost. You do not have to attack it, and you probably should not.
