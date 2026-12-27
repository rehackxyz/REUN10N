#!/usr/bin/env python3
"""Textbook RSA with e=3, no padding, on a short message: c is an exact cube."""
import pathlib
import random

def is_probable_prime(n, rounds=40):
    if n < 2: return False
    for p in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for _ in range(rounds):
        a = random.randrange(2, n - 1)
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else:
            return False
    return True

def gen_prime(bits, rng):
    while True:
        n = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
        if is_probable_prime(n): return n

rng = random.Random(90210)
flag = b"rectf26{sm4ll_m3ss4g3_n0_p4dd1ng_n0_pr0bl3m}"
m = int.from_bytes(flag, "big")
while True:
    p, q = gen_prime(1024, rng), gen_prime(1024, rng)
    if (p - 1) % 3 == 0 or (q - 1) % 3 == 0:   # e must be coprime to phi
        continue
    n = p * q
    if m ** 3 < n:            # the whole vulnerability, in one line
        break
e, d = 3, pow(3, -1, (p - 1) * (q - 1))
c = pow(m, e, n)
assert pow(c, d, n) == m
out = f"""paperdesk transit key exchange - leaked parameters
n = {n}
e = {e}
c = {c}
"""
pathlib.Path(__file__).resolve().parent.parent.joinpath("dist/params.txt").write_text(out)
print("bits(n)", n.bit_length(), "bits(m)", m.bit_length(), "m^3 < n:", m**3 < n)
