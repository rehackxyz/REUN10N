#!/usr/bin/env python3
"""Solution for mobile-dex-warmup ("Keystone Notes").

An .apk is a zip. `classes.dex` is the compiled code, and every string constant
lives in a plain table inside it, so no device is needed: unzip, read the DEX
string table, and the vault's tape and schedule are right there.

The Java is:

    tape   = Base64.decode(TAPE)         // the stored blob
    k_i    = sched[i % 8] ^ (i * 7)
    flag_i = tape[i] ^ k_i

so the string table plus base64 plus one XOR loop is the whole solve.

Usage:  python3 solution/solve.py [--apk dist/keystone-notes.apk]
"""
import argparse
import base64
import pathlib
import re
import struct
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


def dex_strings(data: bytes) -> list[str]:
    """Every string in a DEX file, in table order."""
    if data[:4] != b"dex\n":
        raise ValueError("not a dex file")
    count, table = struct.unpack_from("<II", data, 0x38)
    out = []
    for i in range(count):
        off = struct.unpack_from("<I", data, table + 4 * i)[0]
        p, shift, _n = off, 0, 0
        while True:                        # uleb128 utf16 length
            b = data[p]
            p += 1
            shift += 7
            if not b & 0x80:
                break
        end = data.index(b"\x00", p)
        out.append(data[p:end].decode("utf-8", "replace"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", default=str(ROOT / "dist" / "keystone-notes.apk"))
    args = ap.parse_args()

    strings = dex_strings(zipfile.ZipFile(args.apk).read("classes.dex"))
    print(f"[*] {len(strings)} strings in classes.dex")

    # the tape is the long base64 blob, the schedule is the 16-digit hex string
    tapes, scheds = [], []
    for s in strings:
        if len(s) >= 32 and re.fullmatch(r"[A-Za-z0-9+/=]+", s):
            try:
                tapes.append(base64.b64decode(s, validate=True))
            except Exception:
                pass
        if re.fullmatch(r"[0-9a-fA-F]{16}", s):
            scheds.append(bytes.fromhex(s))

    print(f"[*] {len(tapes)} base64 blob(s), {len(scheds)} schedule(s)")

    for tape in tapes:
        for sched in scheds:
            plain = bytes(t ^ ((sched[i % len(sched)] ^ (i * 7)) & 0xFF)
                          for i, t in enumerate(tape))
            m = FLAG_RE.search(plain.decode("latin-1"))
            if m:
                print("[+] XOR with sched ^ (i*7) unwrapped the tape")
                print(m.group(0))
                print(m.group(0))
                return 0

    print("[-] no flag recovered")
    return 1


if __name__ == "__main__":
    sys.exit(main())
