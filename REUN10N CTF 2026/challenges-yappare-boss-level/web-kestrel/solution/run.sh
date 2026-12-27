#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

FLAG="$(tr -d '[:space:]' < solution/flag.txt)"
HOST_FLAG=/flag
PORT=8099

cleanup() {
  docker compose down -v >/dev/null 2>&1 || true
  rm -f "$HOST_FLAG" 2>/dev/null || true
}
trap cleanup EXIT

# The flag is the "host" file that the Docker-socket escape must reach.
printf '%s\n' "$FLAG" > "$HOST_FLAG"
chmod 400 "$HOST_FLAG"

docker compose up -d --build

up=0
for _ in $(seq 1 240); do
  if curl -sf "http://127.0.0.1:$PORT/report" >/dev/null 2>&1; then up=1; break; fi
  sleep 1
done
if [ "$up" -ne 1 ]; then
  echo "[-] service never came up on port $PORT" >&2
  docker compose ps >&2 || true
  docker compose logs --tail 40 >&2 || true
  exit 1
fi

python3 solution/solve.py --url "http://127.0.0.1:$PORT"
