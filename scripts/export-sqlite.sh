#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"
BACKUP_DIR="$PROJECT_DIR/backups"
TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
PYTHON_BIN="$BACKEND_DIR/.venv/bin/python3"

mkdir -p "$BACKUP_DIR"

if [ ! -f "$BACKEND_DIR/db.sqlite3" ]; then
  echo "SQLite database not found at $BACKEND_DIR/db.sqlite3" >&2
  exit 1
fi

if [ ! -x "$PYTHON_BIN" ]; then
  echo "Backend virtual environment not found. Run ./start_backend.sh once first." >&2
  exit 1
fi

cp "$BACKEND_DIR/db.sqlite3" "$BACKUP_DIR/sqlite-$TIMESTAMP.sqlite3"

DATABASE_URL="sqlite:///$BACKEND_DIR/db.sqlite3" \
  "$PYTHON_BIN" "$BACKEND_DIR/manage.py" dumpdata \
  --natural-foreign \
  --natural-primary \
  --exclude contenttypes \
  --exclude auth.permission \
  --exclude admin.logentry \
  --exclude sessions \
  --indent 2 > "$BACKUP_DIR/sqlite-data-$TIMESTAMP.json"

echo "SQLite file backup: $BACKUP_DIR/sqlite-$TIMESTAMP.sqlite3"
echo "Portable Django fixture: $BACKUP_DIR/sqlite-data-$TIMESTAMP.json"
