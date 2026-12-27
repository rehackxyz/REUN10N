#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
out="$(cd "$here/.." && pwd)/dist"
make -C "$here" clean all
cp "$here/ret2win" "$out/ret2win"
# symbols are left in on purpose: this is the easy one
chmod +x "$out/ret2win"
file "$out/ret2win"
