#!/usr/bin/env python3
"""Solution for rev-easy-java-class ("Licence Desk").

`strings` finds nothing: the key is never a string in the class file. The check
compares it one character at a time, which javac turns into immediate operands:

    14: bipush        110          // 'n'
    16: if_icmpne     172

So the secret is spread across the bytecode as the numbers 110, 48, 116, ...
Reading them in order gives the key. Two things make this robust rather than
guessy:

  * the length check (`bipush 15`) and the index operands (`iconst_0`,
    `bipush 10` for index 10) are all below 32, while printable characters are
    not, so filtering to 32..126 leaves exactly the character codes;
  * `javap -c -p` on the shipped class is a one-liner, and the solver uses the
    same tool rather than reimplementing a class-file parser.

The interesting general lesson: a Java class file is documentation. It keeps
method names, field names, string literals and the bytecode itself — that is
why shipping a JAR is not a form of protection.

Usage:  python3 solution/solve.py [--class dist/Checker.class]
"""
import argparse
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")
IMM_RE = re.compile(r"\b(?:bipush|sipush)\s+(-?\d+)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--class", dest="cls", default=str(ROOT / "dist" / "Checker.class"))
    args = ap.parse_args()

    # javap wants a class name and a classpath
    cls = pathlib.Path(args.cls)
    out = subprocess.run(["javap", "-c", "-p", "-cp", str(cls.parent), cls.stem],
                         capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        print(out.stderr.strip())
        return 1
    text = out.stdout

    # only look inside ok(); that is where the comparison lives
    m = re.search(r"boolean ok\(.*?\);(.*?)(?:\n\n|\Z)", text, re.S)
    body = m.group(1) if m else text

    codes = [int(n) for n in IMM_RE.findall(body)]
    key = "".join(chr(c) for c in codes if 32 <= c < 127)
    print(f"[*] {len(codes)} immediates in ok(), {len(key)} printable -> {key!r}")

    out = subprocess.run(["java", "-cp", str(cls.parent), cls.stem], input=key + "\n",
                         capture_output=True, text=True, timeout=60)
    text = out.stdout + out.stderr
    print(text.strip())
    m = FLAG_RE.search(text)
    if not m:
        print("[-] the checker rejected the key")
        return 1
    print(m.group(0))
    print(m.group(0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
