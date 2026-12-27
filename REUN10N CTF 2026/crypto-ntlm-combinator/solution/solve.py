#!/usr/bin/env python3
"""Solution for crypto-ntlm-combinator ("Cached Credential").

NTLM is MD4 over the UTF-16LE password with no salt, so the same password
always produces the same hash and the attack is fully offline.

The handout describes the shape (two rockyou words, no separator), which makes
this a *combinator* attack: every word paired with every other word.

    hashcat -m 1000 -a 1 hashes.txt words.txt words.txt
    john --format=nt --wordlist=words.txt --rules

Usage:  python3 solution/solve.py [--dist dist]
"""
import argparse
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def md4(msg: bytes) -> bytes:
    def F(x, y, z): return (x & y) | (~x & z)
    def G(x, y, z): return (x & y) | (x & z) | (y & z)
    def H(x, y, z): return x ^ y ^ z
    def rol(v, s): return ((v << s) | (v >> (32 - s))) & 0xFFFFFFFF

    ml = len(msg) * 8
    msg = msg + b"\x80" + b"\x00" * ((56 - (len(msg) + 1) % 64) % 64) + struct.pack("<Q", ml)
    a0, b0, c0, d0 = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476
    for off in range(0, len(msg), 64):
        X = struct.unpack("<16I", msg[off:off + 64])
        A, B, C, D = a0, b0, c0, d0
        for i in range(16):
            s = [3, 7, 11, 19][i % 4]
            A = rol((A + F(B, C, D) + X[i]) & 0xFFFFFFFF, s)
            A, B, C, D = D, A, B, C
        for i in range(16):
            k = (i % 4) * 4 + i // 4
            s = [3, 5, 9, 13][i % 4]
            A = rol((A + G(B, C, D) + X[k] + 0x5A827999) & 0xFFFFFFFF, s)
            A, B, C, D = D, A, B, C
        order = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]
        for i in range(16):
            k = order[i]
            s = [3, 9, 11, 15][i % 4]
            A = rol((A + H(B, C, D) + X[k] + 0x6ED9EBA1) & 0xFFFFFFFF, s)
            A, B, C, D = D, A, B, C
        a0 = (a0 + A) & 0xFFFFFFFF
        b0 = (b0 + B) & 0xFFFFFFFF
        c0 = (c0 + C) & 0xFFFFFFFF
        d0 = (d0 + D) & 0xFFFFFFFF
    return struct.pack("<4I", a0, b0, c0, d0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dist", default=str(ROOT / "dist"))
    args = ap.parse_args()
    dist = pathlib.Path(args.dist)

    line = (dist / "hashes.txt").read_text().strip().splitlines()[0]
    user, _uid, _lm, nt = line.split(":")[:4]
    target = bytes.fromhex(nt)
    words = (dist / "words.txt").read_text().split()
    print(f"[*] {user}: NTLM {nt}")
    print(f"[*] combinator: {len(words)} x {len(words)} = {len(words) ** 2:,} candidates")

    for a in words:
        for b in words:
            pw = a + b
            if md4(pw.encode("utf-16-le")) == target:
                print(f"[+] password: {pw}")
                print(f"rectf26{{{pw}}}")
                print(f"rectf26{{{pw}}}")
                return 0

    print("[-] not found")
    return 1


if __name__ == "__main__":
    sys.exit(main())
