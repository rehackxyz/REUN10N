#!/usr/bin/env python3
"""coldstore vault — a misère Nim table.

Four heaps of tokens. On your turn take any positive number from exactly one
heap. Taking the *last* token loses the round. Win six rounds in a row and the
vault opens.

The dealer plays optimally whenever it can reach a losing position for you.
"""
import random
import sys

ROUNDS = 6
FLAG = "rectf26{m1s3r3_n1m_1s_n0t_n0rm4l_n1m}"


def losing(piles):
    """True when the player to move loses with best play (misère Nim)."""
    nonzero = [p for p in piles if p > 0]
    if not nonzero:
        return True                      # no move available: you already lost
    if max(nonzero) > 1:
        x = 0
        for p in piles:
            x ^= p
        return x == 0
    return len(nonzero) % 2 == 1         # only single tokens left


def dealer_move(piles):
    """Pick a move that leaves the player in a losing position, if one exists."""
    options = [(heap, take)
               for heap, size in enumerate(piles)
               for take in range(1, size + 1)]
    good = [(h, t) for h, t in options if losing(_apply(piles, h, t))]
    return random.choice(good or options)


def _apply(piles, heap, take):
    out = list(piles)
    out[heap] -= take
    return out


def show(piles):
    return "  " + "  ".join(f"H{i + 1}={p}" for i, p in enumerate(piles))


def round_start(rng):
    """A heap layout the player can win from with correct play."""
    while True:
        piles = [rng.randint(1, 7) for _ in range(4)]
        if not losing(piles):
            return piles


def main() -> None:
    rng = random.Random()
    print("coldstore vault :: misere nim")
    print(f"Four heaps, take from one per turn, taking the LAST token loses.")
    print(f"Win {ROUNDS} rounds in a row and the vault opens.\n")
    wins = 0
    while wins < ROUNDS:
        piles = round_start(rng)
        print(f"-- round {wins + 1}/{ROUNDS} --")
        print(show(piles))
        while True:
            print("your move (heap take), q to quit: ", end="", flush=True)
            line = sys.stdin.readline()
            if not line:
                return
            line = line.strip()
            if line in ("q", "quit"):
                print("the vault stays shut")
                return
            try:
                heap_s, take_s = line.split()
                heap, take = int(heap_s) - 1, int(take_s)
            except ValueError:
                print("usage: <heap 1-4> <count>")
                continue
            if not (0 <= heap < len(piles)) or take < 1 or take > piles[heap]:
                print("not a legal move")
                continue
            piles[heap] -= take
            if not any(piles):
                print("you took the last token. round lost.\n")
                wins = 0
                break
            print(show(piles))
            heap, take = dealer_move(piles)
            piles[heap] -= take
            print(f"dealer takes {take} from H{heap + 1}")
            print(show(piles))
            if not any(piles):
                print("dealer took the last token. round won.\n")
                wins += 1
                break
    print("the vault opens.")
    print(FLAG)


if __name__ == "__main__":
    main()
