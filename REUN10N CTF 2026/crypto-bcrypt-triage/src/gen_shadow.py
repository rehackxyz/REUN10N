#!/usr/bin/env python3
"""Builds the bcrypt handout: a three-line shadow file with three cost factors.

Deterministic: the salts come from sha256(seed), masked to bcrypt's 22-character
base64 with the four padding bits cleared (which is why the last character is
always one of '.', 'E', 'U', 'k').

Run from the challenge root:  python3 src/gen_shadow.py
"""
import hashlib
import pathlib

import bcrypt

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
ITOA64 = "./0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

# legacy: a generated secret (not crackable), editor: a rockyou word at rank 177,
# admin: another generated secret. Only one of the three is a dictionary word.
ACCOUNTS = [
    ("legacy", "Zq7-K2mQ9pR4tW8xV1nB", 6, b"legacy-2026"),
    ("editor", "pepper", 10, b"editor-2026"),
    ("admin", "V9-hT3vY6cN0sL5pQ2wR", 12, b"admin-2026"),
]


def salt(rounds: int, seed: bytes) -> bytes:
    raw = hashlib.sha256(seed).digest()[:16]
    out, i = "", 0
    while i < 16:
        c1 = raw[i]
        c2 = raw[i + 1] if i + 1 < 16 else 0
        c3 = raw[i + 2] if i + 2 < 16 else 0
        out += ITOA64[c1 & 0x3F]
        out += ITOA64[((c1 >> 6) & 0x03) | ((c2 & 0x0F) << 2)]
        out += ITOA64[((c2 >> 4) & 0x0F) | ((c3 & 0x03) << 4)]
        out += ITOA64[(c3 >> 2) & 0x3F]
        i += 3
    out = out[:22]
    out = out[:-1] + ITOA64[ITOA64.index(out[-1]) & 0x30]   # clear padding bits
    return f"$2b${rounds:02d}${out}".encode()


def main() -> int:
    DIST.mkdir(parents=True, exist_ok=True)
    lines = []
    for i, (user, pw, rounds, seed) in enumerate(ACCOUNTS, start=1001):
        h = bcrypt.hashpw(pw.encode(), salt(rounds, seed)).decode()
        home = "/srv/legacy" if user == "legacy" else f"/home/{user}"
        shell = "/usr/sbin/nologin" if user == "legacy" else "/bin/bash"
        lines.append(f"{user}:{h}:{i}:{i}::{home}:{shell}")
    (DIST / "shadow.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
