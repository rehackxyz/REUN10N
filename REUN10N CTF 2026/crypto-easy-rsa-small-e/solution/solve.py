#!/usr/bin/env python3
"""Solution for crypto-easy-rsa-small-e ("Transit Keys").

Textbook RSA: e = 3, no padding. The message is short, so m**3 is smaller than
n and the ciphertext is the *exact* cube of the plaintext:

    c = m^3 mod n = m^3          (because m^3 < n)

An integer cube root recovers m, with no factoring at all. This is why RSA
needs padding (OAEP), and why "e = 3" is on every list of RSA pitfalls.

`m ** (1/3)` in floating point is not good enough for a 2000-bit number, so the
solver does an integer cube root with Newton's method and verifies by re-cubing.

Usage:  python3 solution/solve.py [--params dist/params.txt]
"""
import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(rb"rectf26\{[^}]+\}")


def iroot3(n: int) -> int:
    """floor(n ** (1/3)) exactly, by Newton's method."""
    if n < 0:
        raise ValueError
    if n == 0:
        return 0
    x = 1 << ((n.bit_length() + 2) // 3)
    while True:
        y = (2 * x + n // (x * x)) // 3
        if y >= x:
            break
        x = y
    while x ** 3 > n:
        x -= 1
    while (x + 1) ** 3 <= n:
        x += 1
    return x


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--params", default=str(ROOT / "dist" / "params.txt"))
    a = ap.parse_args()
    vals = dict(re.findall(r"^(\w+) = (\d+)$", pathlib.Path(a.params).read_text(), re.M))
    n, e, c = int(vals["n"]), int(vals["e"]), int(vals["c"])
    print(f"[*] n is {n.bit_length()} bits, e = {e}")

    if e != 3:
        print("[-] this solver is for the e=3 case")
        return 1
    m = iroot3(c)
    if m ** 3 != c:
        print("[-] c is not an exact cube: the message was longer than n^(1/3)")
        return 1
    print("[*] c is an exact cube, so m = c^(1/3) with no factoring")
    text = m.to_bytes((m.bit_length() + 7) // 8, "big")
    print(text.decode("latin-1"))
    hit = FLAG_RE.search(text)
    if not hit:
        print("[-] no flag in the plaintext")
        return 1
    flag = hit.group(0).decode()
    print(flag)
    print(flag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
