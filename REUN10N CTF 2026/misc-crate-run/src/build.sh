#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
out="$(cd "$here/.." && pwd)/dist/crate-run"
gcc -O2 -static -o "$out" "$here/crate-run.c" 2>/dev/null || \
    gcc -O2 -o "$out" "$here/crate-run.c"
strip "$out" 2>/dev/null || true
file "$out"
