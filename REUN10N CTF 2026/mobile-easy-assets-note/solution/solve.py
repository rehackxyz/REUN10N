#!/usr/bin/env python3
"""Solution for mobile-easy-assets-note ("Field Note").

An .apk is a zip. `classes.dex` is compiled code, `resources.arsc` is compiled
resources — but `assets/` is neither. It is copied verbatim and read at runtime
with an AssetManager stream, so it is the one place in an APK where plain text
stays plain text.

`unzip -p app.apk assets/field-note.txt` is the whole solve; the token inside is
base64.

Usage:  python3 solution/solve.py [--apk dist/paperdesk-assets.apk]
"""
import argparse, base64, pathlib, re, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", default=str(ROOT / "dist" / "paperdesk-assets.apk"))
    a = ap.parse_args()
    z = zipfile.ZipFile(a.apk)
    assets = [n for n in z.namelist() if n.startswith("assets/")]
    print(f"[*] apk entries: {len(z.namelist())}, assets: {assets}")
    for name in assets:
        text = z.read(name).decode("utf-8", "replace")
        print(f"[*] --- {name} ---")
        print(text.strip())
        for tok in re.findall(r"token:\s*(\S+)", text):
            plain = base64.b64decode(tok, validate=True).decode()
            print(f"[*] decoded token: {plain}")
            m = FLAG_RE.search(plain)
            if m:
                print(m.group(0)); print(m.group(0)); return 0
    print("[-] no flag in assets")
    return 1


if __name__ == "__main__":
    sys.exit(main())
