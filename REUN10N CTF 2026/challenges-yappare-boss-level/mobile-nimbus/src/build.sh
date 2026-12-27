#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
challenge="$(cd "$here/.." && pwd)"
repo="$(cd "$challenge/../../.." && pwd)"

python3 "$here/generate.py"
mkdir -p "$challenge/dist"
"$repo/tools/android/build_apk.sh" "$here/app" "$challenge/dist/nimbus.apk"
