#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATABASE_BACKUP="${1:-}"
MEDIA_BACKUP="${2:-}"

if [ -z "$DATABASE_BACKUP" ] || [ ! -f "$DATABASE_BACKUP" ]; then
  echo "Usage: $0 /path/to/postgres.sql [/path/to/media.tar.gz]" >&2
  exit 1
fi

cd "$PROJECT_DIR"

set -a
source .env
set +a

echo "This replaces data in the configured PostgreSQL database. Press Ctrl+C to cancel."
read -r -p "Type RESTORE to continue: " confirmation
[ "$confirmation" = "RESTORE" ] || exit 1

docker compose stop backend
docker compose exec -T postgres psql --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" < "$DATABASE_BACKUP"

if [ -n "$MEDIA_BACKUP" ]; then
  if [ ! -f "$MEDIA_BACKUP" ]; then
    echo "Media backup not found: $MEDIA_BACKUP" >&2
    exit 1
  fi
  docker compose run --rm -T backend sh -c "rm -rf /app/media/* && tar -xzf - -C /app/media" < "$MEDIA_BACKUP"
fi

docker compose start backend
echo "Restore complete. Check docker compose logs and verify the application."
