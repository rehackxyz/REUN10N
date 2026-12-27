#!/usr/bin/env python3
"""Solution for crypto-easy-dh-small-group ("Key Exchange").

Diffie-Hellman is only as strong as the group. Here p is 40 bits, so the
discrete logarithm of A (or B) is ~2^20 work with baby-step giant-step:

    x = i*m + j  =>  g^(i*m) = A * g^(-j)      with m = ceil(sqrt(p))

Build a table of g^(-j) for j < m, then walk i and look for a match.

Recovering a (Alice's private exponent) gives the shared secret S = B^a, and
the ciphertext is XORed with a sha256 keystream keyed by S.

The lesson: "we use Diffie-Hellman" says nothing about security until you say
which group. 2048-bit MODP is fine; a 40-bit prime is a handshake you can
brute-force on a laptop while the coffee brews.

Usage:  python3 solution/solve.py [--handshake dist/handshake.txt]
"""
import argparse, hashlib, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(rb"rectf26\{[^}]+\}")


def bsgs(g, h, p):
    """smallest x with g^x == h (mod p), or None."""
    m = math.isqrt(p) + 1
    table = {}
    e = 1
    for j in range(m):
        table.setdefault(e, j)
        e = (e * g) % p
    factor = pow(g, -m, p)          # g^(-m)
    gamma = h
    for i in range(m + 1):
        if gamma in table:
            return i * m + table[gamma]
        gamma = (gamma * factor) % p
    return None


def keystream(secret: int, n: int) -> bytes:
    out, i = b"", 0
    while len(out) < n:
        out += hashlib.sha256(secret.to_bytes(8, "big") + i.to_bytes(4, "big")).digest()
        i += 1
    return out[:n]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--handshake", default=str(ROOT / "dist" / "handshake.txt"))
    a = ap.parse_args()
    text = pathlib.Path(a.handshake).read_text()
    p = int(re.search(r"^p = (\d+)", text, re.M).group(1))
    g = int(re.search(r"^g = (\d+)", text, re.M).group(1))
    A = int(re.search(r"^A = (\d+)", text, re.M).group(1))
    B = int(re.search(r"^B = (\d+)", text, re.M).group(1))
    ct = bytes.fromhex(re.search(r"^ciphertext = ([0-9a-f]+)", text, re.M).group(1))
    print(f"[*] p is {p.bit_length()} bits -> ~2^{(p.bit_length()+1)//2} steps of BSGS")

    secret = bsgs(g, A, p)
    if secret is None:
        print("[-] discrete log failed")
        return 1
    print(f"[*] recovered Alice's exponent a = {secret}")
    S = pow(B, secret, p)
    pt = bytes(x ^ y for x, y in zip(ct, keystream(S, len(ct))))
    print(pt.decode("latin-1"))
    hit = FLAG_RE.search(pt)
    if not hit:
        print("[-] wrong secret")
        return 1
    flag = hit.group(0).decode()
    print(flag)
    print(flag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
