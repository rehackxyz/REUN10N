#!/usr/bin/env bash
# Rebuild the handout APK. The .ab backup was produced with src/gen/Gen.java
# (see solution/WRITEUP.md).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../../.." && pwd)"
"$repo/tools/android/build_apk.sh" "$here/app" "$(cd "$here/.." && pwd)/dist/coldstore-field.apk"
