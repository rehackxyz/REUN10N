#!/usr/bin/env python3
"""Build the challenge handout: transcript, public key and the locked vault.

Run from the challenge root:  python3 src/gen_transcript.py
"""
import hashlib
import json
import os
import pathlib
import secrets
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ec import N, mul  # noqa: E402
import loose_threads as lt  # noqa: E402

ROOT = HERE.parent
DIST = ROOT / "dist"
N_SIGS = 48
FLAG = "rectf26{0n3_byt3_p3r_s1gn4tur3_1s_3n0ugh}"


def keystream(key: bytes, n: int) -> bytes:
    out = b""
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(key + ctr.to_bytes(4, "big")).digest()
        ctr += 1
    return out[:n]


def vault_seal(secret: bytes, flag: bytes) -> bytes:
    key = hashlib.sha256(b"coldstore-vault/v1|" + secret).digest()
    return bytes(a ^ b for a, b in zip(flag, keystream(key, len(flag))))


def main() -> int:
    DIST.mkdir(parents=True, exist_ok=True)

    sk = secrets.randbelow(N - 1) + 1
    pk = mul(sk)
    entropy = lt.EntropyStream(secrets.token_bytes(32))

    sigs = []
    for i in range(N_SIGS):
        # each attestation is a distinct, deterministic operator message
        msg = f"attest:{i:04d}:coldstore/vault".encode()
        r, s, health = lt.sign(sk, msg, entropy)
        sigs.append(
            {
                "msg": msg.hex(),
                "r": f"{r:064x}",
                "s": f"{s:064x}",
                "health": health,
            }
        )

    transcript = {
        "product": "coldstore-sign 2.4.1",
        "curve": "secp256k1",
        "pubkey": "04" + f"{pk[0]:064x}" + f"{pk[1]:064x}",
        "note": "health = high byte of the nonce, as reported by the appliance",
        "signatures": sigs,
    }
    (DIST / "transcript.json").write_text(json.dumps(transcript, indent=2) + "\n")

    d_bytes = sk.to_bytes(32, "big")
    (DIST / "vault.enc").write_bytes(vault_seal(d_bytes, FLAG.encode()))

    print(f"[+] wrote {N_SIGS} signatures")
    print(f"[+] vault sealed under d = {d_bytes.hex()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
