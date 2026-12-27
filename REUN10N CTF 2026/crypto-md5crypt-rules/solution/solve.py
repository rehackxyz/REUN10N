#!/usr/bin/env python3
"""Solution for crypto-md5crypt-rules ("Shadow Entry").

md5crypt ($1$) is 1000 rounds of MD5 with a salt: too slow for brute force,
fast enough that a wordlist plus a *rule file* still wins. The rule is the
interesting part - it is what turns `princess` into `pr1nc3ss`.

    john --wordlist=words.txt --rules shadow.txt
    hashcat -m 500 -r best64.rule passwd.txt words.txt

This solver writes the leetspeak rule itself (at most two substitutions, which
is what the handout says) and verifies with the C library's crypt(3).

Usage:  python3 solution/solve.py [--dist dist]
"""
import argparse
import ctypes
import ctypes.util
import itertools
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEET = {"a": "4", "e": "3", "i": "1", "o": "0", "s": "5"}
libcrypt = ctypes.CDLL(ctypes.util.find_library("crypt") or "libcrypt.so.1")
libcrypt.crypt.restype = ctypes.c_char_p
libcrypt.crypt.argtypes = [ctypes.c_char_p, ctypes.c_char_p]


def variants(word: str):
    yield word
    spots = [i for i, ch in enumerate(word) if ch in LEET]
    for k in (1, 2):
        for combo in itertools.combinations(spots, k):
            out = list(word)
            for i in combo:
                out[i] = LEET[out[i]]
            yield "".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dist", default=str(ROOT / "dist"))
    args = ap.parse_args()
    dist = pathlib.Path(args.dist)

    entry = (dist / "passwd.txt").read_text().strip().splitlines()[0]
    user, want = entry.split(":")[0], entry.split(":")[1]
    setting = "$".join(want.split("$")[:3]) + "$"
    words = (dist / "words.txt").read_text().split()
    print(f"[*] {user}: {want}")
    print(f"[*] rule attack over {len(words)} words, up to two leet substitutions")

    tried = 0
    for word in words:
        for cand in variants(word):
            tried += 1
            if libcrypt.crypt(cand.encode(), setting.encode()).decode() == want:
                print(f"[+] password: {cand}  ({tried:,} candidates)")
                print(f"rectf26{{{cand}}}")
                print(f"rectf26{{{cand}}}")
                return 0

    print(f"[-] not found after {tried:,} candidates")
    return 1


if __name__ == "__main__":
    sys.exit(main())
