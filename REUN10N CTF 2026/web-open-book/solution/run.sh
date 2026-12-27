#!/usr/bin/env bash
# Full end-to-end check: build & start the challenge, solve it, tear it down.
set -euo pipefail
cd "$(dirname "$0")/.."

cleanup() { docker compose down -v --remove-orphans >/dev/null 2>&1 || true; }
trap cleanup EXIT

echo "[*] building and starting the target"
docker compose up -d --build >/dev/null

echo "[*] waiting for the portal"
up=0
for _ in $(seq 1 120); do
    if (exec 3<>/dev/tcp/127.0.0.1/8080) 2>/dev/null; then exec 3<&- 3>&-; up=1; break; fi
    sleep 1
done
if [ "$up" -ne 1 ]; then
    echo "[-] service never came up on port 8080" >&2
    docker compose ps >&2 || true
    docker compose logs --tail 20 >&2 || true
    exit 1
fi

python3 solution/solve.py --url http://127.0.0.1:8080
