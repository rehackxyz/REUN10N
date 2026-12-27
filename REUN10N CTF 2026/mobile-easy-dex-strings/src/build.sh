#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../../.." && pwd)"
"$repo/tools/android/build_apk.sh" "$here/app" "$(cd "$here/.." && pwd)/dist/paperdesk-dexstrings.apk"
