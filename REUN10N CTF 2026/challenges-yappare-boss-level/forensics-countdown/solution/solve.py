#!/usr/bin/env python3
"""End-to-end solver for forensics-countdown.

The player is handed a single file: dist/New_Year_2025.zip

  1. unzip -> New_Year_2025.png is actually an LNK; its arguments are a
     powershell -enc <base64 utf-16le> command line                 [part 1]
  2. decode the PowerShell -> it drops M.hta (base64)               [part 2]
  3. M.hta has a base64-obfuscated JS body -> decodes a "certificate"
     blob that is really a zip (wct9039.tmp)
  4. unzip the container -> winp.exe + id.data                      [part 3]
  5. winp.exe: XOR key "123456789" -> config (Starts with ########) [part 4]
     winp.exe: hex blob -> RC4 keyed on plaintext length            [part 5]
"""
import base64
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
ZIP = os.path.join(DIST, "New_Year_2025.zip")


# ---------------- RC4 (same as the payload) ----------------
def rc4(data: bytes, key: bytes) -> bytes:
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 0xFF
        S[i], S[j] = S[j], S[i]
    i = j = 0
    out = bytearray()
    for b in data:
        i = (i + 1) & 0xFF
        j = (j + S[i]) & 0xFF
        S[i], S[j] = S[j], S[i]
        out.append(b ^ S[(S[i] + S[j]) & 0xFF])
    return bytes(out)


def b64d(s):
    s = s.strip()
    s += "=" * (-len(s) % 4)
    return base64.b64decode(s)


def part1_and_hta():
    with zipfile.ZipFile(ZIP) as z:
        name = z.namelist()[0]
        lnk = z.read(name)

    # LNK stores strings as utf-16le; decode at both byte alignments and find -enc
    text = None
    for off in (0, 1):
        t = lnk[off:].decode("utf-16le", errors="ignore")
        if "-enc" in t:
            text = t
            break
    if text is None:
        raise RuntimeError("part1: no -enc argument in shortcut")

    m = re.search(r"-enc\s+([A-Za-z0-9+/=]+)", text)
    if not m:
        raise RuntimeError("part1: base64 argument not found")
    ps = base64.b64decode(m.group(1)).decode("utf-16le", errors="replace")

    p1 = re.search(r"# campaign:\s*([0-9a-f]+)", ps)
    if not p1:
        raise RuntimeError("part1: campaign marker not found")

    h = re.search(r"\$h='([A-Za-z0-9+/=]+)'", ps)
    if not h:
        raise RuntimeError("part2: hta base64 not found")
    hta = base64.b64decode(h.group(1)).decode("utf-8", errors="replace")

    jb = re.search(r'eval\(b64\("([A-Za-z0-9+/=]+)"\)\)', hta)
    if not jb:
        raise RuntimeError("part2: eval(b64(...)) not found")
    js = b64d(jb.group(1)).decode("utf-8", errors="replace")

    p2 = re.search(r"// build id:\s*([0-9a-f]+)", js)
    if not p2:
        raise RuntimeError("part2: build-id not found in js")

    return p1.group(1), p2.group(1), js


def container(js):
    c = re.search(r'var c = "([A-Za-z0-9+/=]+)"', js)
    if not c:
        raise RuntimeError("part3: certificate base64 not found")
    return base64.b64decode(c.group(1))


def winp_parts(container_bytes):
    import io
    with zipfile.ZipFile(io.BytesIO(container_bytes)) as z:
        id_data = z.read("id.data").decode().strip()
        winp = z.read("winp.exe")

    # part4: XOR key is the classic Korplug/Poison Ivy string
    key = b"123456789"
    cfg = None
    for i in range(len(winp)):
        if winp[i] ^ key[0] == ord("#"):
            chunk = bytes(b ^ key[j % len(key)] for j, b in enumerate(winp[i:i + 400]))
            if chunk.startswith(b"########"):
                cfg = chunk
                break
    if cfg is None:
        raise RuntimeError("part4: xor config not found")
    p4 = re.search(rb"hwid=([0-9a-f]+)", cfg).group(1).decode()

    # part5: hex blob, RC4 key = decimal length of plaintext
    m = re.search(rb"[0-9a-f]{60,}", winp)
    if not m:
        raise RuntimeError("part5: hex blob not found")
    blob = bytes.fromhex(m.group(0).decode())
    p5s = rc4(blob, str(len(blob)).encode()).decode("utf-8", errors="replace")
    p5 = re.search(r"seek=([0-9a-f]+)", p5s).group(1)

    return id_data, p4, p5


def main():
    p1, p2, js = part1_and_hta()
    cont = container(js)
    p3, p4, p5 = winp_parts(cont)
    parts = [p1, p2, p3, p4, p5]
    flag = "rectf26{" + "_".join(parts) + "}"
    print("[*] parts:", parts)
    print(flag)
    if not re.fullmatch(r"rectf26\{[^}]+\}", flag):
        sys.exit("[!] assembled flag looks wrong")
    print("[+] OK")


if __name__ == "__main__":
    main()
