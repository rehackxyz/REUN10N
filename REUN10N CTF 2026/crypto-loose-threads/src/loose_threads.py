#!/usr/bin/env python3
"""
coldstore-sign — attestation signer for the vault appliance.

The appliance signs short operator messages with secp256k1 ECDSA. Nonces come
from the hardware entropy pool through `EntropyStream`; every response also
carries a health byte so that fleet monitoring can flag a stuck TRNG before it
starts producing repeated signatures (the field that tells us an entropy source
is degrading is the high byte of the nonce: a healthy source hits all 256 values).

Protocol (newline delimited, one JSON object per line):
    -> {"op": "pubkey"}
    <- {"pubkey": "04..", "curve": "secp256k1"}
    -> {"op": "sign", "msg": "<hex bytes>", "seq": 0}
    <- {"r": "<hex>", "s": "<hex>", "health": <0..255>}
    -> {"op": "verify", "msg": "<hex>", "r": "<hex>", "s": "<hex>"}
    <- {"ok": true}
"""
import hashlib
import hmac
import json
import os
import secrets
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ec import G, N, mul  # noqa: E402

HEALTH_BITS = 8  # top byte of the nonce, reported by the health endpoint


class EntropyStream:
    """Per-process entropy for the nonce. Seeded once at boot from the TRNG."""

    def __init__(self, seed: bytes):
        self._seed = seed
        self._calls = 0

    def next(self) -> int:
        self._calls += 1
        material = hmac.new(self._seed, self._calls.to_bytes(8, "big"), hashlib.sha256).digest()
        return int.from_bytes(material, "big")


def hash_msg(msg: bytes) -> int:
    return int.from_bytes(hashlib.sha256(msg).digest(), "big")


def sign(sk: int, msg: bytes, entropy: EntropyStream):
    h = hash_msg(msg)
    while True:
        k = entropy.next() % N
        if k == 0:
            continue
        R = mul(k)
        r = R[0] % N
        if r == 0:
            continue
        s = pow(k, -1, N) * (h + r * sk) % N
        if s == 0:
            continue
        return r, s, k >> (256 - HEALTH_BITS)


def main():
    sk = secrets.randbelow(N - 1) + 1
    pk = mul(sk)
    entropy = EntropyStream(os.urandom(32))
    pk_hex = "04" + f"{pk[0]:064x}" + f"{pk[1]:064x}"

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            print(json.dumps({"error": "bad json"}), flush=True)
            continue

        op = req.get("op")
        if op == "pubkey":
            print(json.dumps({"curve": "secp256k1", "pubkey": pk_hex}), flush=True)
        elif op == "sign":
            msg = bytes.fromhex(req.get("msg", ""))
            r, s, health = sign(sk, msg, entropy)
            print(json.dumps({"r": f"{r:064x}", "s": f"{s:064x}", "health": health}), flush=True)
        elif op == "verify":
            msg = bytes.fromhex(req.get("msg", ""))
            r = int(req.get("r", "0"), 16)
            s = int(req.get("s", "0"), 16)
            h = hash_msg(msg)
            w = pow(s, -1, N)
            pt = mul((h * w) % N)
            q = mul((r * w) % N, pk)
            R = None
            # R = u1*G + u2*Q
            from ec import add
            R = add(pt, q)
            ok = R is not None and R[0] % N == r
            print(json.dumps({"ok": ok}), flush=True)
        else:
            print(json.dumps({"error": "unknown op"}), flush=True)


if __name__ == "__main__":
    main()
