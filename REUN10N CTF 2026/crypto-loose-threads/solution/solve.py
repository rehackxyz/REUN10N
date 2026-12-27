#!/usr/bin/env python3
"""Solution for crypto-loose-threads ("Loose Threads").

Every attestation ships `health = k >> 248`, the top byte of the ECDSA nonce.
With the nonce's upper bits known, each signature becomes a linear equation in
the private key with a small unknown error, which is exactly a Hidden Number
Problem: build the Boneh-Venkatesan lattice, LLL-reduce it, and read the key
out of the short vector. The vault key is derived from d, so recovering d
decrypts the flag.

Usage:  python3 solution/solve.py [--dist dist]
"""
import argparse
import hashlib
import json
import pathlib
import sys

from fpylll import IntegerMatrix, LLL

ROOT = pathlib.Path(__file__).resolve().parent.parent

# secp256k1
P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
GX = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
GY = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
LEAK_BITS = 8


def ec_add(p, q):
    if p is None:
        return q
    if q is None:
        return p
    if p[0] == q[0] and (p[1] + q[1]) % P == 0:
        return None
    if p == q:
        lam = 3 * p[0] * p[0] * pow(2 * p[1], -1, P) % P
    else:
        lam = (q[1] - p[1]) * pow(q[0] - p[0], -1, P) % P
    x = (lam * lam - p[0] - q[0]) % P
    return x, (lam * (p[0] - x) - p[1]) % P


def ec_mul(k, point=(GX, GY)):
    out = None
    addend = point
    while k:
        if k & 1:
            out = ec_add(out, addend)
        addend = ec_add(addend, addend)
        k >>= 1
    return out


def load(dist: pathlib.Path):
    t = json.loads((dist / "transcript.json").read_text())
    pk = t["pubkey"]
    pub = (int(pk[2:66], 16), int(pk[66:130], 16))
    sigs = []
    for s in t["signatures"]:
        h = int.from_bytes(hashlib.sha256(bytes.fromhex(s["msg"])).digest(), "big")
        sigs.append((int(s["r"], 16), int(s["s"], 16), s["health"], h))
    return pub, sigs


def hnp(pub, sigs, leak_bits=LEAK_BITS, m=None):
    """Return the private key, or None.

    k_i = s_i^-1 (h_i + r_i d) mod n, so  A_i d + C_i - c_i n = e_i  with
    e_i < 2^(256-leak_bits) after subtracting the reported high byte.  A short
    vector of the lattice below encodes (e_i, B*d, n*B), so after LLL the key
    falls out of any row whose B-coordinate is a multiple of B.
    """
    bound = 1 << (256 - leak_bits)
    sigs = sigs[:m] if m else sigs
    mm = len(sigs)
    A, C = [], []
    for r, s, high, h in sigs:
        w = pow(s, -1, N)
        A.append((w * r) % N)                       # coefficient of d
        C.append((w * h - high * bound) % N)        # constant part

    dim = mm + 2
    B = IntegerMatrix(dim, dim)
    for i in range(mm):
        B[i, i] = N * N                             # clears the c_i n terms
    for i in range(mm):
        B[mm, i] = N * A[i]
        B[mm + 1, i] = N * C[i]
    B[mm, mm] = bound
    B[mm + 1, mm + 1] = N * bound
    LLL.reduction(B)

    for row in range(dim):
        for sign in (1, -1):
            num = sign * int(B[row, mm])
            if num and num % bound == 0:
                d = (num // bound) % N
                if d and ec_mul(d) == pub:
                    return d
    return None


def keystream(key: bytes, n: int) -> bytes:
    out, ctr = b"", 0
    while len(out) < n:
        out += hashlib.sha256(key + ctr.to_bytes(4, "big")).digest()
        ctr += 1
    return out[:n]


def open_vault(blob: bytes, d: int) -> bytes:
    key = hashlib.sha256(b"coldstore-vault/v1|" + d.to_bytes(32, "big")).digest()
    return bytes(a ^ b for a, b in zip(blob, keystream(key, len(blob))))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dist", default=str(ROOT / "dist"))
    args = ap.parse_args()
    dist = pathlib.Path(args.dist)

    pub, sigs = load(dist)
    print(f"[*] {len(sigs)} signatures, {LEAK_BITS} leaked nonce bits")

    d = None
    # Full transcript first; if the lattice ever misses, retry with fewer
    # signatures (a shorter basis is sometimes friendlier).
    for m in (len(sigs), len(sigs) - 4, len(sigs) - 8, len(sigs) // 2):
        if m < 12:
            continue
        d = hnp(pub, sigs, LEAK_BITS, m)
        print(f"[*] lattice m={m}: {'recovered' if d else 'no luck'}")
        if d:
            break
    if not d:
        print("[-] attack failed")
        return 1

    print(f"[+] d = {d:064x}")
    plain = open_vault((dist / "vault.enc").read_bytes(), d)
    flag = plain.decode("latin-1").strip()
    print(f"[+] vault: {flag}")
    print(flag)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
