#!/usr/bin/env python3
"""Solution for mobile-jni-veil ("Coldstore Veil").

Same idea as Coldstore Shard, one step further along:

  * the plain C core is `static`, so the only export is the JNI entry point -
    there is nothing to `dlsym("vault_check")`;
  * the comparison table is stored encrypted and the keystream that unlocks it
    is built at runtime, so reading .rodata tells you nothing;
  * the body is a flattened dispatcher (`while (1) switch (pc)`), which makes
    the decompiler output long and boring.

None of that stops you from *calling* it. A JNI function only ever touches the
JNIEnv function table, so solution/tools/jniharness.c builds that table by hand
- slot 169 GetStringUTFChars returns the pointer it was given, slot 170 does
nothing - and hands the entry point a fake JNIEnv plus our candidate string as
the jstring. Under qemu-user that is a working oracle on a laptop.

Usage:  python3 solution/solve.py [--apk dist/coldstore-veil.apk]
"""
import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
HARNESS = pathlib.Path(__file__).resolve().parent / "tools" / "jniharness"
QEMU = shutil.which("qemu-aarch64") or shutil.which("qemu-aarch64-static")
SYSROOT = "/usr/aarch64-linux-gnu"
SYMBOL = "Java_com_coldstore_veil_Vault_nativeCheck"


def ask(so: pathlib.Path, candidates: list[bytes]) -> list[int]:
    payload = b"".join(c + b"\n" for c in candidates)
    out = subprocess.run(
        [QEMU, "-L", SYSROOT, str(HARNESS), str(so), SYMBOL],
        input=payload, capture_output=True, timeout=120)
    if out.returncode != 0:
        raise SystemExit(f"harness failed: {out.stderr.decode()[:300]}")
    return [int(x) for x in out.stdout.split()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", default=str(ROOT / "dist" / "coldstore-veil.apk"))
    args = ap.parse_args()

    work = pathlib.Path(tempfile.mkdtemp(prefix="veil-"))
    so = work / "libveil.so"
    so.write_bytes(zipfile.ZipFile(args.apk).read("lib/arm64-v8a/libveil.so"))
    print(f"[*] driving {SYMBOL} under {QEMU} with a hand-built JNIEnv")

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
    print(f"[+] {len(known)}-byte veiled key recovered")
    print(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
