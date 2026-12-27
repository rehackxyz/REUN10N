#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../../.." && pwd)"
root="$(cd "$here/.." && pwd)"
"$here/native/build.sh"
"$repo/tools/android/build_apk.sh" "$here/app" "$root/dist/coldstore-shard.apk"
# the QA harness that stands in for a device (arm64, runs under qemu-user)
aarch64-linux-gnu-gcc -O1 -o "$root/solution/tools/harness" "$root/solution/tools/harness.c" -ldl
