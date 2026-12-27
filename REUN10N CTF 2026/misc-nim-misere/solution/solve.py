#!/usr/bin/env python3
"""Solution for misc-nim-misere ("coldstore vault").

Misère Nim: four heaps, take from exactly one heap, and the player who takes
the last token *loses*. The dealer plays optimally — it always moves to a
position that is lost for whoever is next to move.

So the bot only needs one function: a position is lost for the player to move
when

    max(heaps) > 1  and  xor(heaps) == 0      (normal-play rule still applies)
    max(heaps) <= 1 and  count(ones) is odd   (the endgame flips)

and a winning move is any move after which the opponent is in such a position.
Note what this is *not*: plain xor-Nim. Reducing the xor to zero wins normal
Nim; under misère the same move eventually hands you the last token. A bot that
only knows xor loses every round at the end.

Usage:  python3 solution/solve.py [--host 127.0.0.1] [--port 8096]
"""
import argparse
import re
import socket
import sys

HEAPS = re.compile(r"H1=(\d+)\s+H2=(\d+)\s+H3=(\d+)\s+H4=(\d+)")


def lost_for_mover(piles: list[int]) -> bool:
    nz = [p for p in piles if p > 0]
    if not nz:
        return True
    if max(nz) > 1:
        x = 0
        for p in piles:
            x ^= p
        return x == 0
    return len(nz) % 2 == 1


def winning_move(piles: list[int]) -> tuple[int, int]:
    """(heap_index, take) that leaves the dealer lost, else any legal move."""
    for heap, size in enumerate(piles):
        for take in range(1, size + 1):
            probe = list(piles)
            probe[heap] -= take
            if lost_for_mover(probe):
                return heap, take
    for heap, size in enumerate(piles):          # nothing wins: stay legal
        if size:
            return heap, 1
    return 0, 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8096)
    args = ap.parse_args()

    s = socket.create_connection((args.host, args.port), timeout=10)
    s.settimeout(1.0)
    buf = ""
    rounds = 0

    while True:
        try:
            chunk = s.recv(4096)
        except socket.timeout:
            chunk = b""
        if chunk:
            buf += chunk.decode("utf-8", "replace")
            continue
        if "rectf26{" in buf:
            break
        if "your move" in buf:
            found = HEAPS.findall(buf)
            if not found:
                break
            piles = [int(x) for x in found[-1]]
            heap, take = winning_move(piles)
            rounds += 1
            print(f"[{rounds:2d}] heaps={piles} -> take {take} from H{heap + 1}")
            s.sendall(f"{heap + 1} {take}\n".encode())
            buf = buf.rsplit("your move", 1)[-1]
            continue
        if not chunk and ("round lost" in buf or "vault stays shut" in buf):
            print("[-] lost a round; the game resets")
            break

    text = buf
    m = re.search(r"rectf26\{[^}]+\}", text)
    if not m:
        print("[-] no flag in the transcript")
        print(text[-400:])
        return 1
    print(m.group(0))
    print(m.group(0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
