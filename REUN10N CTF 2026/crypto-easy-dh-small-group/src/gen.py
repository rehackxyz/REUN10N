#!/usr/bin/env python3
"""Diffie-Hellman in a 40-bit group: the discrete log is a lunch break."""
import hashlib, pathlib, random

def is_prime(n):
    if n < 2: return False
    for p in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37):
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else: return False
    return True

rng = random.Random(4242)
while True:
    p = rng.getrandbits(40) | 1 | (1 << 39)
    if is_prime(p) and (p - 1) % 2 == 0: break
g = 5
a, b = rng.randrange(2, p - 2), rng.randrange(2, p - 2)
A, B = pow(g, a, p), pow(g, b, p)
S = pow(B, a, p)
assert S == pow(A, b, p)

def keystream(secret, n):
    out = b""
    i = 0
    while len(out) < n:
        out += hashlib.sha256(secret.to_bytes(8, "big") + i.to_bytes(4, "big")).digest()
        i += 1
    return out[:n]

flag = b"rectf26{4_40_b1t_gr0up_15_n0t_4_gr0up}"
ct = bytes(x ^ y for x, y in zip(flag, keystream(S, len(flag))))
out = f"""paperdesk key exchange, captured parameters
p = {p}
g = {g}
A = {A}        # alice public
B = {B}        # bob public
ciphertext = {ct.hex()}
# the session key is sha256(shared_secret || counter) as a keystream
# shared_secret is an integer; counter is a 4-byte big-endian block index
"""
pathlib.Path(__file__).resolve().parent.parent.joinpath("dist/handshake.txt").write_text(out)
print("p bits", p.bit_length(), "S", S)
