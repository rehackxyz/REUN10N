#!/usr/bin/env python3
"""Solution for misc-easy-zip-password ("Bundle").

ZipCrypto (the "traditional PKWARE encryption" that `zip -e` still produces) is
a stream cipher built from CRC32 and three 32-bit words. It has two problems
that matter here:

  * it does not stretch the password at all, so a guess costs microseconds;
  * there is no integrity check beyond a 1-byte header check, so wrong guesses
    are rejected almost immediately.

That makes a 12-word candidate list a fraction of a second of work. The point
of the challenge is not that this password was weak — it is that the *format*
makes any password cheap to try, which is why tools like hashcat have a ZIP
mode and why 7-Zip/AES-256 exists.

Python's zipfile can decrypt ZipCrypto given a password, so the solver reads the
candidate list and tries each one.

Usage:  python3 solution/solve.py [--zip dist/bundle.zip] [--words dist/candidates.txt]
"""
import argparse
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=str(ROOT / "dist" / "bundle.zip"))
    ap.add_argument("--words", default=str(ROOT / "dist" / "candidates.txt"))
    a = ap.parse_args()

    zf = zipfile.ZipFile(a.zip)
    names = zf.namelist()
    print(f"[*] archive entries: {names}")
    encrypted = all(i.flag_bits & 0x1 for i in zf.infolist())
    print(f"[*] traditional encryption: {encrypted}")

    words = [w.strip() for w in pathlib.Path(a.words).read_text().splitlines() if w.strip()]
    print(f"[*] {len(words)} candidates")

    target = "flag.txt" if "flag.txt" in names else names[-1]
    for i, pw in enumerate(words, 1):
        try:
            data = zf.read(target, pwd=pw.encode())
        except (RuntimeError, zipfile.BadZipFile):
            continue
        print(f"[*] candidate {i}: {pw!r} opens the archive")
        text = data.decode("latin-1")
        print(text.strip())
        m = FLAG_RE.search(text)
        if m:
            print(m.group(0))
            print(m.group(0))
            return 0
    print("[-] no candidate worked")
    return 1


if __name__ == "__main__":
    sys.exit(main())
