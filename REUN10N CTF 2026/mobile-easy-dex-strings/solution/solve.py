#!/usr/bin/env python3
"""Solution for mobile-easy-dex-strings ("Three Pieces").

DEX keeps every string literal in one table (`string_ids`), whether or not the
code still uses it — the same property that makes `strings` useful on Java
class files. The licence here is built by concatenating three literals at
runtime, so no single entry is the answer, and a decompiler shows the `+`
operators but the table is enough.

The solver reads the table, then does a prefix-growth search: start from any
entry that is a prefix of the flag, and extend while the result stays a prefix
of `rectf26{...}`. That is deterministic — no guessing about fragment order,
because the table is sorted by string content, not by source order.

DEX string encoding: `string_ids` holds file offsets; each string is a
uleb128 UTF-16 length, the bytes, and a NUL, in MUTF-8.

Usage:  python3 solution/solve.py [--apk dist/paperdesk-dexstrings.apk]
"""
import argparse, pathlib, re, struct, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"^rectf26\{[^}]*\}$")
START = "rectf26{"


def plausible(cur: str) -> bool:
    """Still on the way to a flag, either side of the opening brace."""
    return START.startswith(cur) or (cur.startswith(START) and "}" not in cur)


def dex_strings(data: bytes) -> list[str]:
    if data[:4] != b"dex\n":
        raise ValueError("not a dex file")
    count, table = struct.unpack_from("<II", data, 0x38)
    out = []
    for i in range(count):
        off = struct.unpack_from("<I", data, table + 4 * i)[0]
        p = off
        while data[p] & 0x80:           # skip uleb128 length
            p += 1
        p += 1
        end = data.index(b"\x00", p)
        out.append(data[p:end].decode("utf-8", "replace"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", default=str(ROOT / "dist" / "paperdesk-dexstrings.apk"))
    a = ap.parse_args()
    z = zipfile.ZipFile(a.apk)
    strings = dex_strings(z.read("classes.dex"))
    print(f"[*] {len(strings)} strings in classes.dex")

    # the app labels its fragments PD<n>: so the order is not a guess
    parts = {}
    for s in strings:
        m = re.fullmatch(r"PD(\d):(.*)", s)
        if m:
            parts[int(m.group(1))] = m.group(2)
    if parts:
        joined = "".join(parts[n] for n in sorted(parts))
        print(f"[*] numbered fragments found: {parts}")
        print(joined)
        print(joined)
        return 0 if FLAG_RE.match(joined) else 1

    cands = [s for s in strings if s and len(s) <= 16 and re.fullmatch(r"[A-Za-z0-9_{}]+", s)]
    # prefix growth: extend any partial flag with any candidate, a few rounds deep
    frontier = [s for s in cands if s.startswith("rectf") or s.startswith("r")]
    found = set()
    for depth in range(4):
        nxt = []
        for cur in frontier:
            if FLAG_RE.match(cur):
                found.add(cur)
                continue
            if not plausible(cur):
                continue
            nxt.extend(cur + s for s in cands if len(cur + s) <= 80)
        frontier = nxt[:5000]
        if not frontier:
            break
    if not found:
        print("[-] could not assemble a flag")
        return 1
    # the app joins every part, so the longest assembly is the real one
    best = max(found, key=len)
    if len(found) > 1:
        print(f"[*] {len(found)} assemblies match the flag shape; "
              f"taking the longest (the app appends every part)")
    print(best)
    print(best)
    return 0


if __name__ == "__main__":
    sys.exit(main())
