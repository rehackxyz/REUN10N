#!/usr/bin/env python3
"""Solution for mobile-jni-shard ("Coldstore Shard").

The check lives in lib/arm64-v8a/libshard.so inside the APK, and it returns
the index of the first byte that does not match (or -1 when the whole key
scans clean). That return value is a per-byte oracle.

Running arm64 code needs no phone: qemu-user executes the shared object fine.
solution/tools/harness.c is a twenty-line stand-in for the JVM - it dlopens
the library, calls the exported check once per stdin line and prints the
result - so one qemu process answers 95 candidates per position.

Usage:  python3 solution/solve.py [--apk dist/coldstore-shard.apk]
"""
import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
HARNESS = pathlib.Path(__file__).resolve().parent / "tools" / "harness"
QEMU = shutil.which("qemu-aarch64") or shutil.which("qemu-aarch64-static")
SYSROOT = "/usr/aarch64-linux-gnu"


def ask(so: pathlib.Path, candidates: list[bytes]) -> list[int]:
    payload = b"".join(c + b"\n" for c in candidates)
    out = subprocess.run(
        [QEMU, "-L", SYSROOT, str(HARNESS), str(so)],
        input=payload, capture_output=True, timeout=120)
    if out.returncode != 0:
        raise SystemExit(f"harness failed: {out.stderr.decode()[:300]}")
    return [int(x) for x in out.stdout.split()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", default=str(ROOT / "dist" / "coldstore-shard.apk"))
    args = ap.parse_args()

    work = pathlib.Path(tempfile.mkdtemp(prefix="shard-"))
    so = work / "libshard.so"
    so.write_bytes(zipfile.ZipFile(args.apk).read("lib/arm64-v8a/libshard.so"))
    print(f"[*] {so.name} {so.stat().st_size} bytes, driving it with {QEMU}")

    alphabet = [bytes([c]) for c in range(0x20, 0x7F)]
    known = b""
    while True:
        if ask(so, [known])[0] == -1:
            break
        idx = len(known)
        results = ask(so, [known + c for c in alphabet])
        hit = [c for c, r in zip(alphabet, results) if r != idx]
        if not hit:
            print(f"[-] oracle stalled at {idx}")
            return 1
        known += hit[0]
        if len(known) > 200:
            print("[-] no terminator")
            return 1

    text = known.decode()
    print(f"[+] {len(known)}-byte shard key recovered")
    print(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
