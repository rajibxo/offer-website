#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$ROOT_DIR/logs"

mkdir -p "$LOG_DIR"

if command -v lsof >/dev/null 2>&1; then
  (lsof -ti :8000 || true; lsof -ti :5173 || true) | sort -u | xargs -r kill || true
fi

cd "$ROOT_DIR/backend"

if [ ! -x ".venv/bin/python3" ]; then
  python3 -m venv .venv
fi

".venv/bin/python3" -m pip install -r requirements.txt > "$LOG_DIR/backend-install.log" 2>&1
".venv/bin/python3" manage.py migrate > "$LOG_DIR/backend-migrate.log" 2>&1

if [ ! -f "db.sqlite3" ]; then
  ".venv/bin/python3" manage.py seed_data > "$LOG_DIR/backend-seed.log" 2>&1
fi

nohup ".venv/bin/python3" manage.py runserver 8000 > "$LOG_DIR/backend.log" 2>&1 &
echo $! > "$LOG_DIR/backend.pid"

cd "$ROOT_DIR/frontend"

if command -v pnpm >/dev/null 2>&1; then
  PM="pnpm"
elif command -v corepack >/dev/null 2>&1; then
  corepack enable
  PM="pnpm"
else
  PM="npm"
fi

if [ ! -d "node_modules" ]; then
  "$PM" install > "$LOG_DIR/frontend-install.log" 2>&1
fi

nohup "$PM" dev > "$LOG_DIR/frontend.log" 2>&1 &
echo $! > "$LOG_DIR/frontend.pid"

echo "OfferKi started in the background."
echo "Website: http://localhost:5173/"
echo "Backend/admin: http://localhost:8000/"
echo "Stop it with: $ROOT_DIR/stop_website.sh"
