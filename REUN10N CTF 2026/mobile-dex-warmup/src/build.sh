#!/usr/bin/env bash
# Rebuild the handout APK. Toolchain: see <repo>/tools/README.md
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../../.." && pwd)"
"$repo/tools/android/build_apk.sh" "$here/app" "$(cd "$here/.." && pwd)/dist/keystone-notes.apk"
