#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP_DIR="$PROJECT_DIR/backups"
TIMESTAMP="$(date +%Y%m%d-%H%M%S)"

cd "$PROJECT_DIR"

if [ ! -f .env ]; then
  echo "Missing $PROJECT_DIR/.env" >&2
  exit 1
fi

set -a
source .env
set +a

mkdir -p "$BACKUP_DIR"

docker compose exec -T postgres pg_dump \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  --clean \
  --if-exists > "$BACKUP_DIR/postgres-$TIMESTAMP.sql"

docker compose exec -T backend tar -czf - -C /app/media . > "$BACKUP_DIR/media-$TIMESTAMP.tar.gz"

echo "Database backup: $BACKUP_DIR/postgres-$TIMESTAMP.sql"
echo "Media backup: $BACKUP_DIR/media-$TIMESTAMP.tar.gz"
