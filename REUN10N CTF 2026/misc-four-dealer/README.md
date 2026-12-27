# connect-four :: coldstore dealer

**Category:** misc · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A Connect Four console with a dealer that plays properly: minimax, alpha-beta
> pruning, four plies of lookahead, and no randomness anywhere.

```
nc <host> 8097
```

## Rules

* Seven columns, six rows; gravity applies.
* You are **X** and move first. The dealer is **O**.
* Win three rounds in a row. A loss or a draw resets the streak.
* The dealer's search depth is stated in the banner.

## Notes

* No guessing: the rules are the standard ones, the dealer's lookahead is
  published, and the board is drawn after every move.
* The dealer is deterministic, so a line that beats it once beats it every
  time — but it is three rounds, not one.
* Connect Four is a solved game. That is a fact about the game, not about this
  implementation.
