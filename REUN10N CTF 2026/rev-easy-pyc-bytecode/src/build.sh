#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
out="$(cd "$here/.." && pwd)/dist"
python3 -c "import sys; sys.path.insert(0, '$here'); import checker_src" >/dev/null
python3 -m py_compile "$here/checker_src.py"
cp "$here/__pycache__"/checker_src.*.pyc "$out/checker.pyc"
rm -rf "$here/__pycache__"
ls -l "$out/checker.pyc"
