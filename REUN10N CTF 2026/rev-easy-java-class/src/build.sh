#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
out="$(cd "$here/.." && pwd)/dist"
javac -encoding UTF-8 -d "$out" "$here/Checker.java"
rm -f "$out/"*.class.bak
ls -l "$out"/Checker.class
