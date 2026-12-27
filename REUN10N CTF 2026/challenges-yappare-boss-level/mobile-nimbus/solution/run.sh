#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

# make sure the APK and gateway config exist
bash src/build.sh >/dev/null

cleanup() { docker compose down -v >/dev/null 2>&1 || true; }
trap cleanup EXIT

docker compose up -d --build

up=0
for _ in $(seq 1 120); do
  if curl -sf http://127.0.0.1:8124/ >/dev/null 2>&1; then up=1; break; fi
  sleep 1
done
if [ "$up" -ne 1 ]; then
  echo "[-] gateway never came up on 8124" >&2
  docker compose logs --tail 20 >&2 || true
  exit 1
fi

python3 solution/solve.py --url http://127.0.0.1:8124
