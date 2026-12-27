#!/usr/bin/env python3
"""Solution for mobile-easy-native-elf ("Native Check").

Native code in an APK lives in `lib/<abi>/lib*.so` — ordinary ELF shared
objects, shipped uncompressed-enough to be extracted with `unzip`. "In native
code" is not a hiding place: it is a different file format in the same zip.

The constant here is a blob in `.rodata`, XORed with one byte, preceded by a
marker string. Extract the .so, find the marker, decode the bytes after it.

A note on why this is still a fair challenge: on a real device you would also
see the library in `/data/app/.../lib/`, and `frida`/`ghidra` would show the
same bytes. Static extraction needs no device at all.

Usage:  python3 solution/solve.py [--apk dist/paperdesk-native.apk]
"""
import argparse, pathlib, re, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(rb"rectf26\{[^}]+\}")
KEY = 0x5A
MARK = b"PDNATIVE1"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", default=str(ROOT / "dist" / "paperdesk-native.apk"))
    a = ap.parse_args()
    z = zipfile.ZipFile(a.apk)
    libs = [n for n in z.namelist() if n.startswith("lib/") and n.endswith(".so")]
    print(f"[*] native libraries: {libs}")
    for name in libs:
        blob = z.read(name)
        at = blob.find(MARK)
        if at < 0:
            continue
        print(f"[*] {name}: marker at {at:#x} in .rodata")
        start = at + len(MARK)
        while blob[start] == 0:
            start += 1
        end = blob.index(b"\x00", start)
        decoded = bytes(b ^ KEY for b in blob[start:end])
        print(f"[*] {end - start} bytes XOR {KEY:#04x} -> {decoded.decode('latin-1')}")
        m = FLAG_RE.search(decoded)
        if m:
            print(m.group(0).decode()); print(m.group(0).decode()); return 0
    print("[-] no flag in the native libraries")
    return 1


if __name__ == "__main__":
    sys.exit(main())
