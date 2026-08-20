#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DOMAIN_NAME="${1:-}"
EMAIL_ADDRESS="${2:-}"

if [ -z "$DOMAIN_NAME" ] || [ -z "$EMAIL_ADDRESS" ]; then
  echo "Usage: $0 example.com admin@example.com" >&2
  exit 1
fi

cd "$PROJECT_DIR"
mkdir -p certbot/www certbot/conf

docker compose up -d nginx

docker run --rm \
  -v "$PROJECT_DIR/certbot/www:/var/www/certbot" \
  -v "$PROJECT_DIR/certbot/conf:/etc/letsencrypt" \
  certbot/certbot:latest certonly \
  --webroot \
  --webroot-path /var/www/certbot \
  --email "$EMAIL_ADDRESS" \
  --agree-tos \
  --no-eff-email \
  -d "$DOMAIN_NAME" \
  -d "www.$DOMAIN_NAME"

echo "Certificate created. Run: ./scripts/enable-https.sh $DOMAIN_NAME"
