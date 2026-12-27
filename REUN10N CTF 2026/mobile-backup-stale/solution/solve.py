#!/usr/bin/env python3
"""Solution for mobile-backup-stale ("Coldstore Field").

Two artifacts, no device:

  * field-notes.ab is an `adb backup` stream: four plain-text header lines
    ("ANDROID BACKUP", version, compressed flag, encryption) followed by a
    zlib-compressed tar. Version 5 / compressed=1 / encryption=none means we
    can just inflate and untar it - `allowBackup` was left on, and nobody set
    a backup password.
  * coldstore-field.apk holds the wrapper: the prefs store iv||ciphertext and
    the salt, and the app derives AES-256 from sha256(salt || PHRASE) with
    PHRASE a constant in classes.dex.

So: unpack the backup, read the two prefs values, take the phrase out of the
DEX string table, and decrypt. The phrase is not hardcoded here - the solver
tries every printable string from the DEX, which is how you would do it if you
did not trust your reading of the decompiler.

Usage:  python3 solution/solve.py [--dir dist]
"""
import argparse
import base64
import hashlib
import io
import pathlib
import re
import struct
import sys
import tarfile
import zipfile
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


# --------------------------------------------------------------------------- AES
SBOX = bytes([

    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,

])
INV = [0] * 256
for _i, _v in enumerate(SBOX):
    INV[_v] = _i
RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36, 0x6c, 0xd8, 0xab, 0x4d, 0x9a]


def _xt(a):
    a <<= 1
    return (a ^ 0x1B) & 0xFF if a & 0x100 else a


def _mul(a, b):
    out = 0
    for _ in range(8):
        if b & 1:
            out ^= a
        a = _xt(a)
        b >>= 1
    return out


def _expand(key):
    nk, nr = len(key) // 4, len(key) // 4 + 6
    w = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i - 1])
        if i % nk == 0:
            t = [SBOX[b] for b in t[1:] + t[:1]]
            t[0] ^= RCON[i // nk - 1]
        elif nk > 6 and i % nk == 4:
            t = [SBOX[b] for b in t]
        w.append([w[i - nk][j] ^ t[j] for j in range(4)])
    return [sum(w[4 * r:4 * r + 4], []) for r in range(nr + 1)]


def _dec_block(block, rk):
    nr = len(rk) - 1
    s = [b ^ k for b, k in zip(block, rk[nr])]
    for rnd in range(nr - 1, -1, -1):
        t = [0] * 16
        for c in range(4):
            for r in range(4):
                t[((c + r) % 4) * 4 + r] = s[c * 4 + r]
        s = [INV[b] for b in t]
        s = [b ^ k for b, k in zip(s, rk[rnd])]
        if rnd:
            u = [0] * 16
            for c in range(4):
                o = s[c * 4:c * 4 + 4]
                u[c * 4 + 0] = _mul(o[0], 14) ^ _mul(o[1], 11) ^ _mul(o[2], 13) ^ _mul(o[3], 9)
                u[c * 4 + 1] = _mul(o[0], 9) ^ _mul(o[1], 14) ^ _mul(o[2], 11) ^ _mul(o[3], 13)
                u[c * 4 + 2] = _mul(o[0], 13) ^ _mul(o[1], 9) ^ _mul(o[2], 14) ^ _mul(o[3], 11)
                u[c * 4 + 3] = _mul(o[0], 11) ^ _mul(o[1], 13) ^ _mul(o[2], 9) ^ _mul(o[3], 14)
            s = u
    return bytes(s)


def aes_cbc_decrypt(key, iv, data):
    rk = _expand(key)
    out, prev = b"", iv
    for i in range(0, len(data) - len(data) % 16, 16):
        blk = data[i:i + 16]
        out += bytes(a ^ b for a, b in zip(_dec_block(blk, rk), prev))
        prev = blk
    pad = out[-1] if out else 0
    if 0 < pad <= 16 and out.endswith(bytes([pad]) * pad):
        out = out[:-pad]
    return out


# ----------------------------------------------------------------------- helpers
def dex_strings(data: bytes) -> list[str]:
    if data[:4] != b"dex\n":
        raise ValueError("not a dex")
    count, table = struct.unpack_from("<II", data, 0x38)
    out = []
    for i in range(count):
        off = struct.unpack_from("<I", data, table + 4 * i)[0]
        p = off
        while data[p] & 0x80:              # uleb128, we only need to skip it
            p += 1
        p += 1
        end = data.index(b"\x00", p)
        out.append(data[p:end].decode("utf-8", "replace"))
    return out


def read_ab(path: pathlib.Path) -> bytes:
    """Unpack an adb backup (version 5, compressed, unencrypted)."""
    raw = path.read_bytes()
    if not raw.startswith(b"ANDROID BACKUP\n"):
        raise ValueError("not an android backup")
    rest = raw[len(b"ANDROID BACKUP\n"):]
    lines = []
    for _ in range(3):
        nl = rest.index(b"\n")
        lines.append(rest[:nl].decode())
        rest = rest[nl + 1:]
    version, compressed, encryption = lines
    print(f"[*] backup v{version} compressed={compressed} encryption={encryption}")
    if compression_off := (compressed != "1"):
        raise ValueError("uncompressed backups are not the case here")
    if encryption != "none":
        raise ValueError(f"encrypted backup ({encryption}) needs a password")
    body = zlib.decompress(rest)
    out = {}
    with tarfile.open(fileobj=io.BytesIO(body)) as tf:
        for member in tf.getmembers():
            if member.isfile():
                print(f"[*] {member.name} ({member.size} bytes)")
                out[member.name] = tf.extractfile(member).read()
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(ROOT / "dist"))
    args = ap.parse_args()
    dist = pathlib.Path(args.dir)

    files = read_ab(dist / "field-notes.ab")
    prefs = next(v for k, v in files.items() if k.endswith("field.xml"))
    text = prefs.decode("utf-8", "replace")
    salt = bytes.fromhex(re.search(r'name="vault_salt">([0-9a-fA-F]+)<', text).group(1))
    blob = base64.b64decode(re.search(r'name="vault_blob">([A-Za-z0-9+/=]+)<', text).group(1))
    print(f"[*] salt {salt.hex()}  blob {len(blob)} bytes (iv||ciphertext)")

    strings = dex_strings(zipfile.ZipFile(dist / "coldstore-field.apk").read("classes.dex"))
    phrases = [s for s in strings if 4 <= len(s) <= 64 and " " not in s and "/" not in s]
    print(f"[*] trying {len(phrases)} candidate phrases from the DEX string table")

    for phrase in phrases:
        key = hashlib.sha256(salt + phrase.encode()).digest()
        try:
            plain = aes_cbc_decrypt(key, blob[:16], blob[16:])
        except Exception:
            continue
        m = FLAG_RE.search(plain.decode("latin-1"))
        if m:
            print(f"[+] phrase: {phrase!r}")
            print(m.group(0))
            print(m.group(0))
            return 0

    print("[-] no flag recovered")
    return 1


if __name__ == "__main__":
    sys.exit(main())
