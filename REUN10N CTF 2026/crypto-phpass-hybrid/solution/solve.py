#!/usr/bin/env python3
"""Solution for crypto-phpass-hybrid ("WordPress Editor").

phpass ($P$) is a salted MD5 chain: md5(salt || pw), then 2^rounds further
md5(hash || pw). At the low 2^10 iteration count this hash uses, a CPU still
manages about a thousand guesses a second, so a small hybrid attack wins:

    hashcat -m 400 -a 6 wp_users.txt words.txt ?s
    john --format=phpass wp_users.txt

The handout says: a rockyou word plus one punctuation character from ! @ # $.

Usage:  python3 solution/solve.py [--dist dist]
"""
import argparse
import hashlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ITOA64 = "./0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def phpass_encode(digest: bytes) -> str:
    out, i = "", 0
    while i < len(digest):
        cur = digest[i]
        out += ITOA64[cur & 0x3F]
        v = (cur >> 6) & 0x03
        i += 1
        if i < len(digest):
            cur = digest[i]
            v |= (cur & 0x0F) << 2
            out += ITOA64[v]
            v = (cur >> 4) & 0x0F
            i += 1
            if i < len(digest):
                cur = digest[i]
                v |= (cur & 0x03) << 4
                out += ITOA64[v]
                out += ITOA64[(cur >> 2) & 0x3F]
                i += 1
            else:
                out += ITOA64[v]
        else:
            out += ITOA64[v]
    return out


def check(password: str, stored: str) -> bool:
    salt = stored[4:12]
    rounds = 2 ** ITOA64.index(stored[3])
    digest = hashlib.md5((salt + password).encode()).digest()
    for _ in range(rounds):
        digest = hashlib.md5(digest + password.encode()).digest()
    return phpass_encode(digest) == stored[12:]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dist", default=str(ROOT / "dist"))
    args = ap.parse_args()
    dist = pathlib.Path(args.dist)

    user, stored = (dist / "wp_users.txt").read_text().strip().split(":")[:2]
    words = (dist / "words.txt").read_text().split()
    suffixes = "!@#$"
    print(f"[*] {user}: {stored}  (2^{ITOA64.index(stored[3])} iterations)")
    print(f"[*] hybrid: {len(words)} words x {len(suffixes)} suffixes = "
          f"{len(words) * len(suffixes):,} candidates")

    for word in words:
        for ch in suffixes:
            cand = word + ch
            if check(cand, stored):
                print(f"[+] password: {cand}")
                print(f"rectf26{{{cand}}}")
                print(f"rectf26{{{cand}}}")
                return 0

    print("[-] not found")
    return 1


if __name__ == "__main__":
    sys.exit(main())
