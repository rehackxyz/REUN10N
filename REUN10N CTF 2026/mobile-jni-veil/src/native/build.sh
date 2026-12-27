#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
out="$(cd "$here/../.." && pwd)/src/app/lib/arm64-v8a/libveil.so"
aarch64-linux-gnu-gcc -O2 -fPIC -shared -nostdlib -fvisibility=hidden \
    -Wl,-z,relro,-z,now -Wl,-z,noexecstack -o "$out" "$here/vault.c"
aarch64-linux-gnu-strip --strip-unneeded "$out"
echo "built $(stat -c%s "$out") bytes"
