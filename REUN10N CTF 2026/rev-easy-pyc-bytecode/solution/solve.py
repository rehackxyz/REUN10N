#!/usr/bin/env python3
"""Solution for rev-easy-pyc-bytecode ("Compiled Checker").

Only the bytecode is shipped, so `strings` and an editor get you nowhere: the
key is not text in the file, it is a bytes constant in a code object, XORed
with a single byte and only ever decoded at runtime.

The tool for this is the standard library: `dis` to read the bytecode and
`marshal` to get at the constants without executing anything.

    >>> import marshal, types
    >>> code = marshal.loads(open("dist/checker.pyc","rb").read()[16:])
    >>> dis.dis(code)

Two things to know about the handout format:

  * a .pyc is a 16-byte header (magic, flags, mtime/size for the source) and
    then a marshalled code object — the header length depends on the Python
    version, which is why the README names the version;
  * the constants you want live in `co_consts`, recursively, so walk the code
    objects rather than only looking at the top one.

This solver walks the constants, recovers the key by trying every XOR byte and
keeping the result that is all-lowercase-identifier, then runs the shipped
bytecode with that key — which is what a human does after reading `dis.dis`.

Usage:  python3 solution/solve.py [--pyc dist/checker.pyc]
"""
import argparse
import pathlib
import re
import subprocess
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")
IDENT_RE = re.compile(r"^[a-z0-9_]{8,}$")


def constants(code, seen=None):
    """Every constant in this code object and the ones nested in it."""
    if seen is None:
        seen = set()
    out = []
    for c in code.co_consts:
        out.append(c)
        if isinstance(c, types.CodeType) and id(c) not in seen:
            seen.add(id(c))
            out.extend(constants(c, seen))
    return out


def brute(pool):
    for c in pool:
        if not isinstance(c, (bytes, bytearray)):
            continue
        for key in range(256):
            try:
                s = "".join(chr(b ^ key) for b in c)
            except ValueError:
                continue
            if IDENT_RE.match(s):
                yield key, s


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pyc", default=str(ROOT / "dist" / "checker.pyc"))
    args = ap.parse_args()

    raw = pathlib.Path(args.pyc).read_bytes()[:16]
    import marshal

    blob = pathlib.Path(args.pyc).read_bytes()
    # the header is 16 bytes on 3.7+ (magic, flags, mtime, size)
    code = marshal.loads(blob[16:])
    pool = constants(code)
    print(f"[*] {len(pool)} constants across the code objects of {args.pyc}")

    found = list(brute(pool))
    if not found:
        print("[-] no key candidate")
        return 1
    key, licence = found[0]
    print(f"[*] bytes constant XOR {key:#04x} -> {licence!r}")

    out = subprocess.run([sys.executable, args.pyc], input=licence + "\n",
                         capture_output=True, text=True, timeout=30)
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
