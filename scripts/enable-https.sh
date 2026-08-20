#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DOMAIN_NAME="${1:-}"
CERTIFICATE="$PROJECT_DIR/certbot/conf/live/$DOMAIN_NAME/fullchain.pem"

if [ -z "$DOMAIN_NAME" ]; then
  echo "Usage: $0 example.com" >&2
  exit 1
fi

if [ ! -f "$CERTIFICATE" ]; then
  echo "Certificate not found at $CERTIFICATE" >&2
  exit 1
fi

cp "$PROJECT_DIR/nginx/conf.d/default.conf" "$PROJECT_DIR/nginx/conf.d/default.conf.http-backup"
sed "s/__DOMAIN__/$DOMAIN_NAME/g" \
  "$PROJECT_DIR/nginx/https.conf.template" > "$PROJECT_DIR/nginx/conf.d/default.conf"

cd "$PROJECT_DIR"
docker compose exec nginx nginx -t
docker compose restart nginx

echo "HTTPS enabled for $DOMAIN_NAME"
