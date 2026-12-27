#!/usr/bin/env python3
"""Solution for crypto-sha512crypt-cost ("Five Thousand Rounds").

The password is a plain rockyou word - the difficulty is the key derivation,
not the search space. 5000 rounds of SHA-512 per guess means a 5000-word list
takes seconds and the full 14M-line rockyou would take hours on one core.

    hashcat -m 1800 passwd.txt words.txt
    john --wordlist=words.txt passwd.txt

Usage:  python3 solution/solve.py [--dist dist]
"""
import argparse
import ctypes
import ctypes.util
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
libcrypt = ctypes.CDLL(ctypes.util.find_library("crypt") or "libcrypt.so.1")
libcrypt.crypt.restype = ctypes.c_char_p
libcrypt.crypt.argtypes = [ctypes.c_char_p, ctypes.c_char_p]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dist", default=str(ROOT / "dist"))
    args = ap.parse_args()
    dist = pathlib.Path(args.dist)

    entry = (dist / "passwd.txt").read_text().strip().splitlines()[0]
    user, want = entry.split(":")[0], entry.split(":")[1]
    setting = "$".join(want.split("$")[:4]) + "$"
    words = (dist / "words.txt").read_text().split()
    print(f"[*] {user}: {want[:34]}...")
    print(f"[*] straight wordlist, {len(words)} words, against 5000 rounds of SHA-512")

    start = time.time()
    for i, word in enumerate(words, 1):
        if libcrypt.crypt(word.encode(), setting.encode()).decode() == want:
            print(f"[+] password: {word}  ({i:,} candidates at {i / (time.time() - start):.0f}/s)")
            print(f"rectf26{{{word}}}")
            print(f"rectf26{{{word}}}")
            return 0

    print("[-] not found")
    return 1


if __name__ == "__main__":
    sys.exit(main())
