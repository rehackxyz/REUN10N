#!/usr/bin/env python3
"""Solution for rev-easy-xor-checker ("Licence Checker").

No mystery here, which is the point: the licence key is compared against a
table in .rodata that has been XORed with a single byte. `strings` finds
nothing because there is no plain text to find — but a single-byte XOR is not
encryption, it is substitution with a one-character alphabet.

Two ways in, both legitimate:

  * read the disassembly: main() calls decode(licence_enc, 0x5A, ...) and then
    strcmp()s the input against the result, so the key byte is 0x5A;
  * or notice the "PDKEYv1" marker and treat the bytes after it as the table.

This solver does the second (the marker makes the table's location
unambiguous), then just runs the binary with the recovered key — which is what
a player does after reversing it.

Usage:  python3 solution/solve.py [--binary dist/checker]
"""
import argparse
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")
KEY = 0x5A          # read out of the decode() call in main


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--binary", default=str(ROOT / "dist" / "checker"))
    args = ap.parse_args()

    raw = pathlib.Path(args.binary).read_bytes()
    at = raw.find(b"PDKEYv1")
    if at < 0:
        print("[-] table marker not found")
        return 1
    start = at + len(b"PDKEYv1")
    while raw[start] == 0:          # the marker is a C string: skip its terminator
        start += 1
    end = raw.index(b"\x00", start)
    enc = raw[start:end]
    licence = "".join(chr(b ^ KEY) for b in enc)
    print(f"[*] table at {start:#x}, {len(enc)} bytes, single-byte XOR key {KEY:#04x}")
    print(f"[*] decoded licence key: {licence}")

    out = subprocess.run([args.binary], input=licence + "\n", capture_output=True,
                         text=True, timeout=10)
    text = out.stdout + out.stderr
    print(text.strip())
    m = FLAG_RE.search(text)
    if not m:
        print("[-] the checker rejected the recovered key")
        return 1
    print(m.group(0))
    print(m.group(0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
