#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../../.." && pwd)"
app="$here/app"
mkdir -p "$app/lib/arm64-v8a"
JH="$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")"
aarch64-linux-gnu-gcc -shared -fPIC -O1 -I"$JH/include" -I"$JH/include/linux" \
    -o "$app/lib/arm64-v8a/libpapercheck.so" "$app/jni/papercheck.c"
"$repo/tools/android/build_apk.sh" "$app" "$(cd "$here/.." && pwd)/dist/paperdesk-native.apk"
