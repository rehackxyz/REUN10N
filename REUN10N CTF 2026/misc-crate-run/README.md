# crate-run

**Category:** misc · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A small terminal game: three rooms, push every crate onto a goal. It is a
> normal executable, it runs locally, and it prints the vault code when all
> three rooms are cleared.

## What you get

| file | notes |
|------|-------|
| `dist/crate-run` | the game, x86-64, statically linked, stripped |

```bash
chmod +x dist/crate-run && ./dist/crate-run
```

## Controls

| key | action |
|-----|--------|
| `h` `j` `k` `l` (or `a` `s` `w` `d`) | move; walk into a crate to push it |
| `q` | quit |

Symbols: `#` wall, `.` goal, `$` crate, `*` crate on goal, `@` you, `+` you on
a goal.

## Notes

* No guessing and no hidden state: the program draws exactly the board it is
  simulating, and reads moves from stdin.
* Nothing stops you from feeding it a scripted sequence of moves, or from
  having a program work out the sequence for you.
* The rooms get harder, and one of them has a deadlock that looks like
  progress.
