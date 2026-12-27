# crate-run — solution

```
rectf26{s0k0b4n_b0ts_n33d_re4l_s34rch}
```

## 1. It is Sokoban, and Sokoban is a search problem

The game is the classic: push crates onto goals, and you can only push — never
pull — so every push is a commitment. The state you need to search is

```
(player position, set of crate positions)
```

which is exactly the state the program has, because it is a Sokoban clone.

The solve is to write the search. `solution/solve.py` runs the binary, reads
each room from its own drawing, computes a move string, and feeds it back:

```
[*] room 1: 3 crates, 8 moves
[*] room 2: 3 crates, 28 moves
[*] room 3: 2 crates, 37 moves
rectf26{s0k0b4n_b0ts_n33d_re4l_s34rch}
```

Parsing the board is the easy half: every line made only of `# .$*@+` is
board, and the last such block before the `moves> ` prompt is the current room.

## 2. Why plain BFS is not enough

A breadth-first search is correct but the state space is large: 3 crates on ~70
floor cells is already a few million states, and this VM dies of memory long
before it finds a 28-move solution. The fix is A* with two cheap prunings:

* **heuristic** — for each crate, the number of steps to its nearest goal,
  summed. It ignores other crates, so it never overestimates, which keeps it
  admissible;
* **deadlock pruning** — a crate parked in a corner that is not a goal can
  never be moved again (both of its free sides are walls), so any state that
  contains one is discarded before it is queued. That prunes most of the tree.

With those, the same three rooms solve in well under a second each.

## 3. The room that punishes greed

Room 2's goals sit in a dead-end pocket, so the crates must be delivered in the
right order; pushing the nearest crate straight down blocks the pocket and the
room becomes unsolvable. Room 3 is smaller but the wall layout means the
player has to walk around the long way to get behind each crate.

This is why the challenge is "automate it" rather than "solve it by hand": a
human sees the deadlock after one attempt, but a bot has to *prove* the search
space, and the pruning above is the difference between solving and running out
of memory.

## 4. Reproducing

```bash
./src/build.sh                  # rebuild the binary (gcc -O2 -static)
python3 solution/solve.py       # play all three rooms
```

## References

* J. Culberson, *Sokoban is PSPACE-complete* (1997) — the game is hard in
  general, which is why search, not cleverness, is the answer:
  <https://webdocs.cs.ualberta.ca/~joe/Preprints/Sokoban/index.html>
* P. Hart, N. Nilsson, B. Raphael, *A Formal Basis for the Heuristic
  Determination of Minimum Cost Paths* (1968) — A*:
  <https://ieeexplore.ieee.org/document/4082128>
* Sokoban deadlock analysis (corner and freeze deadlocks), the pruning used
  here:
  <https://sokobano.de/wiki/index.php?title=Deadlocks>
* Game-playing bots in general, and why "beat it N times" prompts are not a
  security control:
  <https://owasp.org/www-project-automated-threats-to-web-applications/>
* `gcc` static linking, for shipping a game that runs anywhere:
  <https://gcc.gnu.org/onlinedocs/gcc/Link-Options.html>
