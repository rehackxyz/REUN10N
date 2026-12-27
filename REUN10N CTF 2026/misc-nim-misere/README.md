# coldstore vault

**Category:** misc · **Difficulty:** medium · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> The vault opens for anyone who can beat its dealer six times in a row at a
> four-heap Nim table. The dealer is not careless.

```
nc <host> 8096
```

## Rules

* Four heaps of tokens.
* On your turn, take **one or more** tokens from **exactly one** heap.
* Taking the **last token in play** loses the round.
* Win six rounds in a row; any loss resets the streak to zero.
* The dealer moves to a losing position for you whenever it can.

## Notes

* No guessing: the heaps are printed every turn, and the dealer's rule is
  stated above.
* You have to win every single round, so your play must be correct every time,
  not usually.
* This is a solved game. The last-token rule changes the answer.
