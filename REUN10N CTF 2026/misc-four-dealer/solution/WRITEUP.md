# connect-four :: coldstore dealer — solution

```
rectf26{d3pth_4_l0s3s_t0_d3pth_8}
```

## 1. What the dealer is

Minimax over the seven columns, alpha-beta pruning, centre-first move ordering,
a window-of-four heuristic, depth 4. It never loses to a player who looks one
move ahead, and it is not trying to be subtle.

Connect Four was solved by James Allis in 1988: with perfect play the first
player wins. So the dealer is playing a game it cannot draw, four plies deep,
against an opponent who is allowed to look deeper.

## 2. Out-search it

Same algorithm, more depth, faster board:

```python
MAX_DEPTH = 8                       # the dealer looks 4
def move_bit(mask, c):              # 7 bits per column, 6 rows, bit 6 as a guard
    return (mask + (1 << (c * 7))) & (((1 << 6) - 1) << (c * 7))
def is_win(pos):
    for shift in (1, 6, 7, 8):
        m = pos & (pos >> shift)
        if m & (m >> (2 * shift)):
            return True
```

The bitboard is what makes the depth affordable: a position is two integers, a
move is an add and a mask, and `is_win` is four shifts and two ANDs. Depth 8
runs in seconds, and the whole three-round streak takes about eighteen.

At eight plies the first player's win appears as a *forced* line — a double
threat the dealer's four-ply horizon cannot see forming — so the solver returns
the same winning line every round and the streak is deterministic.

## 3. The bug that cost an hour

The first attempt used a transposition table and *lost* to a depth-4 opponent
while searching eleven plies. The table stored `(depth, value)` and reused the
value whenever the stored depth was at least as large. That is wrong: alpha-beta
returns *bounds*, not exact values, for most nodes. Reusing a fail-low bound as
if it were exact corrupts the parent's comparison, and the search confidently
walks into lost positions.

Two correct options: store the bound type (`EXACT` / `LOWER` / `UPPER`) with the
entry, or drop the table. At depth 8 dropping it is fast enough, so that is what
the shipped solver does. It is worth writing down because "looks deeper but
plays worse" is the classic symptom of exactly this mistake.

## 4. Run it

```
$ python3 solution/solve.py
[*] connected; dealer looks 4 plies ahead, we look 8
[*] round move 1: column 4 (117302 nodes)
...
[*] round move 14: column 6 (4 nodes)
rectf26{d3pth_4_l0s3s_t0_d3pth_8}
```

## References

* J. Allis, *A Knowledge-Based Approach of Connect-Four* (1988) — the
  first-player win, which is why out-searching the dealer is guaranteed rather
  than lucky: <https://www.informatik.uni-trier.de/~fernau/DSL0607/Connect-Four.pdf>
* S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, ch. 5 —
  minimax, alpha-beta, and the bound semantics that the bug in section 3 gets
  wrong.
* C. Shannon, *Programming a Computer for Playing Chess* (1950) — the original
  argument for search over evaluation:
  <https://www.jstor.org/stable/3614472>
* Chess Programming Wiki, *Transposition table* — bound flags, and why storing a
  raw value is a bug: <https://www.chessprogramming.org/Transposition_Table>
* Pascal Pons, *Solving Connect 4* — bitboards and move ordering as used here:
  <http://blog.gamesolver.org/solving-connect-four/01-introduction/>
* OWASP automated threats, on why "beat it N times" is not a security control:
  <https://owasp.org/www-project-automated-threats-to-web-applications/>
