#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FIXTURE_PATH="${1:-}"

if [ -z "$FIXTURE_PATH" ] || [ ! -f "$FIXTURE_PATH" ]; then
  echo "Usage: $0 /absolute/path/to/sqlite-data-YYYYMMDD-HHMMSS.json" >&2
  exit 1
fi

cd "$PROJECT_DIR"

docker compose up -d postgres backend
docker compose exec backend python manage.py migrate --noinput
docker compose cp "$FIXTURE_PATH" backend:/tmp/sqlite-data.json
docker compose exec backend python manage.py loaddata /tmp/sqlite-data.json
docker compose exec backend python manage.py shell -c "from django.apps import apps; from django.core.management.color import no_style; from django.db import connection; statements = connection.ops.sequence_reset_sql(no_style(), list(apps.get_models())); cursor = connection.cursor(); [cursor.execute(statement) for statement in statements]"

echo "SQLite fixture imported into PostgreSQL. Verify the admin, API, users, sellers, and offers before removing any old environment."
