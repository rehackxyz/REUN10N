# Kobold's Vault

**Category:** pwn · **Difficulty:** insane · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> Deep under the kobold warrens lies a vault of unthinkable wealth. You start
> with a little gold, a name, and a hunger for treasure.

A playable terminal RPG. Run it and type `help`.

```
./game
```

## In-game commands

`explore`, `shop`, `buy <idx> <qty>`, `inventory`, `save`, `load`, `vault`,
`help`, `quit`.

## Objective

Open the grand vault. Only whoever actually opens it sees what is inside.

## Notes

- No guessing: everything you need is in the binary and the save files it reads.
- The game is meant to be broken — that is the whole point.
