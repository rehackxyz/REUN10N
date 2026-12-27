#!/usr/bin/env python3
"""Generate the recovery-code constant (VaultData.java) and gateway config.

The flag lives in solution/flag.txt. From it we derive the recovery code that
the app writes to its internal vault at first launch. The code is embedded in
the DEX (base64 of an XOR'd blob) so it is not readable with `strings`, while
the gateway (src/service/config.json) knows it and hands out the flag.
"""
import base64
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FLAG_PATH = os.path.join(ROOT, "solution", "flag.txt")
JAVA_DIR = os.path.join(HERE, "app", "java", "com", "northwind", "nimbus")
SERVICE = os.path.join(HERE, "service")


def main():
    flag = open(FLAG_PATH).read().strip()
    code = hashlib.sha256(("nimbus-recovery:" + flag).encode()).hexdigest()[:24]

    b = code.encode()
    enc = bytes(b[i] ^ (0x23 + i * 5) for i in range(len(b)))
    blob = base64.b64encode(enc).decode()

    with open(os.path.join(JAVA_DIR, "VaultData.java"), "w") as f:
        f.write("package com.northwind.nimbus;\n\n")
        f.write("final class VaultData {\n")
        f.write('    static final String BLOB = "' + blob + '";\n')
        f.write("}\n")

    os.makedirs(SERVICE, exist_ok=True)
    with open(os.path.join(SERVICE, "config.json"), "w") as f:
        json.dump({"code": code, "flag": flag}, f)

    print("recovery code:", code)


if __name__ == "__main__":
    main()
