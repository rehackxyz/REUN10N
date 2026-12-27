#!/usr/bin/env python3
"""Solution for crypto-bcrypt-triage ("Cost Centre").

Three bcrypt hashes, three cost factors:

    legacy  $2b$06$   -> 2^6  =    64 rounds
    editor  $2b$10$   -> 2^10 =  1024 rounds
    admin   $2b$12$   -> 2^12 =  4096 rounds

bcrypt bakes the cost into the hash string, so the first thing to do is read it
and sort the targets by cost. At cost 6 a 500-word list takes seconds; at cost
12 the same list is minutes, and on a full rockyou it would be years.

The solve is therefore triage: cheapest account first, small wordlist, stop as
soon as one falls. Only the editor account is a dictionary password.

    hashcat -m 3200 shadow.txt words.txt
    john --format=bcrypt shadow.txt        (wordlist via --wordlist)

Usage:  python3 solution/solve.py [--dist dist]
"""
import argparse
import pathlib
import re
import sys
import time

import bcrypt

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dist", default=str(ROOT / "dist"))
    args = ap.parse_args()
    dist = pathlib.Path(args.dist)

    entries = []
    for line in (dist / "shadow.txt").read_text().splitlines():
        if not line.strip():
            continue
        f = line.split(":")
        user, h = f[0], f[1]
        cost = int(h.split("$")[2])
        entries.append((cost, user, h))

    words = (dist / "words.txt").read_text().split()
    print(f"[*] {len(entries)} accounts, {len(words)} words")
    for cost, user, h in sorted(entries):
        print(f"    {user:8s} cost {cost:2d} ({2 ** cost:5d} rounds)  {h[:20]}...")

    start = time.time()
    for cost, user, h in sorted(entries):          # cheapest first
        t0 = time.time()
        for i, word in enumerate(words, 1):
            if bcrypt.checkpw(word.encode(), h.encode()):
                rate = i / (time.time() - t0)
                print(f"[+] {user} (cost {cost}) cracked at {i:,} candidates "
                      f"({rate:.0f}/s, {time.time() - start:.1f}s total)")
                print(f"[+] password: {word}")
                print(f"rectf26{{{word}}}")
                print(f"rectf26{{{word}}}")
                return 0
        print(f"[*] {user} (cost {cost}): {len(words)} words, no hit "
              f"({time.time() - t0:.1f}s)")

    print("[-] nothing found")
    return 1


if __name__ == "__main__":
    sys.exit(main())
