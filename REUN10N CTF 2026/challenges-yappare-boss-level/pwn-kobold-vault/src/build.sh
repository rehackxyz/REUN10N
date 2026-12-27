#!/usr/bin/env bash
# Build the game binary, embedding the flag (XOR-obfuscated) from solution/flag.txt.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

FLAG="$(tr -d '[:space:]' < solution/flag.txt)"
mkdir -p dist

python3 - "$FLAG" <<'PY' > src/flag.h
import sys
flag = sys.argv[1]
key = 0x5A
enc = [b ^ key for b in flag.encode()]
print("#pragma once")
print("#define FLAG_XOR 0x5A")
print("static const unsigned char ENC_FLAG[] = {" + ",".join("0x%02x" % b for b in enc) + "};")
print("#define ENC_FLAG_LEN %d" % len(enc))
PY

gcc -O0 -fno-stack-protector -no-pie -static -o dist/game src/game.c
chmod +x dist/game
echo "built dist/game"
