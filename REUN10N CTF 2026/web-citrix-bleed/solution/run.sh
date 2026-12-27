#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
cleanup() { docker compose down -v >/dev/null 2>&1 || true; }
trap cleanup EXIT
docker compose up -d --build
up=0
for _ in $(seq 1 120); do
    if [ "$(curl -s -o /dev/null -w '%{http_code}' --max-time 2 http://127.0.0.1:8110/ || true)" = "200" ]; then up=1; break; fi
    sleep 1
done
if [ "$up" -ne 1 ]; then echo "[-] service never came up on 8110" >&2; docker compose logs --tail 20 >&2; exit 1; fi
python3 solution/solve.py --url http://127.0.0.1:8110
