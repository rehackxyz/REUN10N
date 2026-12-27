#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../../.." && pwd)"
root="$(cd "$here/.." && pwd)"
"$here/native/build.sh"
"$repo/tools/android/build_apk.sh" "$here/app" "$root/dist/coldstore-veil.apk"
aarch64-linux-gnu-gcc -O1 -o "$root/solution/tools/jniharness" \
    "$root/solution/tools/jniharness.c" -ldl
