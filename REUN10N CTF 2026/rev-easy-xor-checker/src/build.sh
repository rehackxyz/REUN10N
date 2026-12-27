#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
out="$(cd "$here/.." && pwd)/dist/checker"
gcc -O0 -o "$out" "$here/checker.c"
chmod +x "$out"
file "$out"
