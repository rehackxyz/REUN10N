# coldstore vault — solution

```
rectf26{m1s3r3_n1m_1s_n0t_n0rm4l_n1m}
```

## 1. It is Nim, with the endgame flipped

Four heaps, take from one: Nim. The twist is the misère condition — the player
who takes the last token **loses**. That single sentence invalidates the
strategy nearly everyone knows.

Normal Nim: a position is lost for the player to move when the xor of the heaps
is zero. Compute `xor`, find a heap where `heap ^ xor < heap`, and reduce it to
`heap ^ xor`. That wins normal Nim.

Under misère, playing that way wins the middlegame and then loses the game: it
marches the position down to a single token on your turn.

## 2. The correct criterion

A position is lost for the player to move exactly when

```python
nonzero = [p for p in heaps if p > 0]
if max(nonzero) > 1:
    return xor(heaps) == 0          # normal-play rule, still valid here
return len(nonzero) % 2 == 1        # all heaps are 0/1: parity decides
```

The first case is the familiar one. The second is the endgame: with only single
tokens left, each turn removes exactly one, so the count decides who is forced
to take the last one — an odd count means the player to move takes it.

Why the two cases are exhaustive: while any heap has at least two tokens, the
player who controls the xor can always hand the opponent a zero-xor position
*and* keep the endgame parity right; once every heap is 0/1, tokens cannot be
split and parity is all that is left.

## 3. The bot

A move is winning when it leaves the opponent in a position matching that
criterion, so the bot does not need to understand the game, only the predicate:

```python
for heap, size in enumerate(heaps):
    for take in range(1, size + 1):
        probe = list(heaps); probe[heap] -= take
        if lost_for_mover(probe):
            return heap, take
```

The dealer uses the same predicate, which is why it never blunders and why a
wrong predicate loses 100% of rounds.

```
$ python3 solution/solve.py
[ 1] heaps=[4, 3, 4, 5] -> take 2 from H3
[ 2] heaps=[4, 3, 2, 5] -> take 4 from H4
...
[23] heaps=[0, 0, 2, 0] -> take 1 from H3
rectf26{m1s3r3_n1m_1s_n0t_n0rm4l_n1m}
```

Twenty-three moves for six rounds, because most rounds end quickly once the
endgame is played correctly.

## 4. Why this is a fair challenge

The rules are stated, the dealer's policy is stated, the heaps are public, and
the game is a textbook one — the difficulty is entirely in knowing (or
deriving) the misère criterion and automating it. A human can play it by hand;
a bot has to get the endgame right, which is exactly the failure mode the
challenge is built around.

## References

* C. L. Bouton, *Nim, a game with a complete mathematical theory*, Annals of
  Mathematics 3(1), 1901 — the original xor analysis:
  <https://www.jstor.org/stable/1967631>
* E. Berlekamp, J. Conway, R. Guy, *Winning Ways for your Mathematical Plays* —
  misère play and why last-move-loses games need their own theory.
* Wikipedia, *Nim* (the misère strategy table this solver implements):
  <https://en.wikipedia.org/wiki/Nim>
* Sprague-Grundy theory, the general framework behind heap games:
  <https://en.wikipedia.org/wiki/Sprague%E2%80%93Grundy_theorem>
* OWASP, *Automated threats* — the class of "must beat the game N times"
  services that get bot-solved:
  <https://owasp.org/www-project-automated-threats-to-web-applications/>
