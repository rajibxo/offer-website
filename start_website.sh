#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
LOG_DIR="$ROOT_DIR/logs"

mkdir -p "$LOG_DIR"

echo "Starting OfferKi from $ROOT_DIR"

if command -v lsof >/dev/null 2>&1; then
  (lsof -ti :8000 || true; lsof -ti :5173 || true) | sort -u | xargs -r kill || true
fi

cd "$BACKEND_DIR"

if [ ! -x ".venv/bin/python3" ]; then
  echo "Creating backend virtual environment..."
  python3 -m venv .venv
fi

".venv/bin/python3" -m pip install -r requirements.txt
".venv/bin/python3" manage.py migrate

if [ ! -f "db.sqlite3" ]; then
  ".venv/bin/python3" manage.py seed_data
fi

echo "Starting Django backend on http://localhost:8000"
".venv/bin/python3" manage.py runserver 8000 > "$LOG_DIR/backend.log" 2>&1 &
BACKEND_PID=$!

cd "$FRONTEND_DIR"

if command -v pnpm >/dev/null 2>&1; then
  PM="pnpm"
elif command -v corepack >/dev/null 2>&1; then
  corepack enable
  PM="pnpm"
else
  PM="npm"
fi

if [ ! -d "node_modules" ]; then
  echo "Installing frontend dependencies with $PM..."
  "$PM" install
fi

echo "Starting Vue frontend on http://localhost:5173"
"$PM" dev > "$LOG_DIR/frontend.log" 2>&1 &
FRONTEND_PID=$!

cleanup() {
  echo
  echo "Stopping OfferKi..."
  kill "$BACKEND_PID" "$FRONTEND_PID" >/dev/null 2>&1 || true
}

trap cleanup EXIT INT TERM

echo
echo "OfferKi is starting."
echo "Website: http://localhost:5173/"
echo "Backend/admin: http://localhost:8000/"
echo "Logs:"
echo "  $LOG_DIR/backend.log"
echo "  $LOG_DIR/frontend.log"
echo
echo "Keep this Terminal window open. Press Ctrl+C here to stop both servers."

sleep 2
open "http://localhost:5173/" >/dev/null 2>&1 || true

wait
