#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v lsof >/dev/null 2>&1; then
  (lsof -ti :8000 || true; lsof -ti :5173 || true) | sort -u | xargs -r kill || true
fi

for pid_file in "$ROOT_DIR"/logs/*.pid; do
  [ -f "$pid_file" ] || continue
  pid="$(cat "$pid_file")"
  kill "$pid" >/dev/null 2>&1 || true
  rm -f "$pid_file"
done

echo "OfferKi stopped."
