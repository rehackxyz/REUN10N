#!/usr/bin/env bash
# Bring the challenge up, solve it, tear it down again.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

cleanup() { docker compose down -v >/dev/null 2>&1 || true; }
trap cleanup EXIT

docker compose up -d --build
up=0
for _ in $(seq 1 120); do
    if (exec 3<>/dev/tcp/127.0.0.1/1337) 2>/dev/null; then exec 3<&- 3>&-; up=1; break; fi
    sleep 1
done
if [ "$up" -ne 1 ]; then
    echo "[-] service never came up on port 1337" >&2
    docker compose ps >&2 || true
    docker compose logs --tail 20 >&2 || true
    exit 1
fi
python3 solution/solve.py --host 127.0.0.1 --port 1337
