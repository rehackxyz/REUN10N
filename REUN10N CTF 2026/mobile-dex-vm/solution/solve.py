#!/usr/bin/env python3
"""Solution for mobile-dex-vm ("Coldstore Lathe").

The app never holds the key as data: assets/program.bin is bytecode for a tiny
stack machine that lives in classes.dex (Vm.run). No device needed - extract
the two files and emulate.

The machine, as the decompiled `switch` reads:

    PUSH imm8      push a constant
    LOADI imm8     r = imm8
    INCR           r = (r + 1) & 0xff
    LOADR          push r
    LOADN          push pool[r]                 pool starts right after the code
    XOR / ADD      binary, 8-bit
    ROL1           rotate the top byte left by one
    EMIT           pop and append to the output
    JNZ addr8      pop; jump when non-zero
    HALT

Blob layout: [codeLen hi][codeLen lo][code][pool]. The blob is XORed with a
pad string that is a constant in the DEX, so the string table gives it up.

Usage:  python3 solution/solve.py [--apk dist/coldstore-lathe.apk]
"""
import argparse
import pathlib
import re
import struct
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")

PUSH, LOADI, INCR, LOADR, LOADN = 0x71, 0x5C, 0x7E, 0x4A, 0x33
XOR, ADD, ROL1, EMIT, JNZ, HALT = 0x22, 0x3C, 0x04, 0x9D, 0x5E, 0x00


def dex_strings(data: bytes) -> list[str]:
    if data[:4] != b"dex\n":
        raise ValueError("not a dex")
    count, table = struct.unpack_from("<II", data, 0x38)
    out = []
    for i in range(count):
        off = struct.unpack_from("<I", data, table + 4 * i)[0]
        p = off
        while data[p] & 0x80:
            p += 1
        p += 1
        end = data.index(b"\x00", p)
        out.append(data[p:end].decode("utf-8", "replace"))
    return out


def run(blob: bytes) -> bytes:
    code_len = (blob[0] << 8) | blob[1]
    pool = 2 + code_len
    st, sp, r, pc, out = [0] * 64, 0, 0, 2, bytearray()
    while True:
        op = blob[pc]
        pc += 1
        if op == PUSH:
            st[sp] = blob[pc]; sp += 1; pc += 1
        elif op == LOADI:
            r = blob[pc]; pc += 1
        elif op == INCR:
            r = (r + 1) & 0xFF
        elif op == LOADR:
            st[sp] = r; sp += 1
        elif op == LOADN:
            st[sp] = blob[pool + r]; sp += 1
        elif op == XOR:
            sp -= 1
            st[sp - 1] ^= st[sp]
        elif op == ADD:
            sp -= 1
            st[sp - 1] = (st[sp - 1] + st[sp]) & 0xFF
        elif op == ROL1:
            st[sp - 1] = ((st[sp - 1] << 1) | (st[sp - 1] >> 7)) & 0xFF
        elif op == EMIT:
            sp -= 1
            out.append(st[sp])
        elif op == JNZ:
            sp -= 1
            pc = blob[pc] if st[sp] else pc + 1
        elif op == HALT:
            return bytes(out)
        else:
            raise ValueError(f"unknown opcode {op:#04x} at {pc - 1}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", default=str(ROOT / "dist" / "coldstore-lathe.apk"))
    args = ap.parse_args()

    z = zipfile.ZipFile(args.apk)
    enc = z.read("assets/program.bin")
    print(f"[*] assets/program.bin {len(enc)} bytes")
    strings = dex_strings(z.read("classes.dex"))

    for pad in strings:
        if not (4 <= len(pad) <= 32) or " " in pad:
            continue
        blob = bytes(b ^ ord(pad[i % len(pad)]) for i, b in enumerate(enc))
        try:
            out = run(blob)
        except Exception:
            continue
        m = FLAG_RE.search(out.decode("latin-1"))
        if m:
            print(f"[*] pad string: {pad!r}, {len(out)} bytes cut")
            print(m.group(0))
            print(m.group(0))
            return 0

    print("[-] no flag recovered")
    return 1


if __name__ == "__main__":
    sys.exit(main())
