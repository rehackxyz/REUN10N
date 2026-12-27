#!/usr/bin/env python3
"""Solution for crypto-netntlmv2-mask ("Rogue Share").

NetNTLMv2 is a challenge/response: the response is
HMAC-MD5(HMAC-MD5(NT-hash, UPPER(user)+domain), server_challenge || blob).
You cannot look it up, you recompute it per candidate - one MD4 for the NT hash
plus two HMAC-MD5s.

The handout narrows the shape to `word + birth year (1970-2005)`, a hybrid
wordlist+mask attack:

    hashcat -m 5600 -a 6 capture.txt words.txt ?d?d?d?d
    john --format=netntlmv2 --wordlist=words.txt --mask=?w?d?d?d?d capture.txt

Usage:  python3 solution/solve.py [--dist dist]
"""
import argparse
import hashlib
import hmac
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

    capture = [l for l in (dist / "capture.txt").read_text().splitlines()
               if l and not l.startswith("#")][0]
    user, _blank, domain, ch_hex, resp_hex, blob_hex = capture.split(":")
    challenge, response, blob = bytes.fromhex(ch_hex), bytes.fromhex(resp_hex), bytes.fromhex(blob_hex)
    words = (dist / "words.txt").read_text().split()
    print(f"[*] {user} @ {domain}, challenge {ch_hex}")
    print(f"[*] hybrid: {len(words)} words x 36 years = {len(words) * 36:,} candidates")

    base = (user.upper() + domain).encode("utf-16-le")
    for word in words:
        for year in range(1970, 2006):
            pw = f"{word}{year}"
            key = hmac.new(md4(pw.encode("utf-16-le")), base, hashlib.md5).digest()
            if hmac.new(key, challenge + blob, hashlib.md5).digest() == response:
                print(f"[+] password: {pw}")
                print(f"rectf26{{{pw}}}")
                print(f"rectf26{{{pw}}}")
                return 0

    print("[-] not found")
    return 1


if __name__ == "__main__":
    sys.exit(main())
