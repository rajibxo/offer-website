# OfferKi Deployment Guide

This guide deploys the existing Vue and Django application without changing its user flows, API routes, authentication, models, or business logic.

## Current application architecture

The supplied project currently runs as two local development processes:

```text
Browser
  |
  +-- Vue 3 + Vite (localhost:5173)
          |
          +-- Django JSON API (localhost:8000/api/)
                  |
                  +-- SQLite (backend/db.sqlite3)
                  +-- Django media (backend/media/)
```

The frontend keeps application state in `App.vue` and uses `frontend/src/services/api.js` for all backend requests. Django provides homepage data, filtering, product comparison, seller registration/login, seller store controls, CSV uploads, and Django admin. Seller access uses the existing `X-Seller-Token` mechanism; Django admin uses Django sessions.

The repository contains Git history beginning with the initial OfferKi upload and the later production-routing update. Earlier application history is also represented by Django migrations and file/runtime records:

- `0001_initial` (June 29, 2026): marketplace categories, sellers, products, offers, reviews, and advertisements.
- `0002` (June 29, 2026): advertisement ordering.
- `0003` (June 29, 2026): site configuration, seller email, and seller login code.
- June 30 changes: seller login/registration, product management, CSV upload, Vue seller dashboard, and production frontend build.
- August 9 changes: Mac startup/background scripts and updated local documentation.

## Runtime architecture

```text
Internet
  |
  +-- Traefik :443 (production) or Nginx :80/:443 (local overlay)
        |-- /             -> Vue production container
        |-- /api/         -> Django + Gunicorn
        |-- /admin/       -> Django + Gunicorn
        |-- /static/      -> collected Django static volume
        +-- /media/       -> persistent backend/media directory
                              |
                              +-- PostgreSQL persistent volume
```

Compose services:

- `frontend`: builds Vue with `pnpm build` and serves `dist/` through an internal Nginx server.
- `backend`: runs Django with Gunicorn, applies migrations, and collects static files during startup.
- Production routing is supplied by the host's external Traefik service through the labels in `docker-compose.yml`.
- Local routing is supplied by `docker-compose.local.yml`, which adds Nginx without changing the production services.
- `postgres`: PostgreSQL 16 with a named persistent data volume.

Every service uses `restart: always`.

## Mac: first Docker test

### Requirements

Install Docker Desktop for Mac. Docker Desktop includes Docker Engine and Docker Compose.

Confirm installation:

```bash
docker --version
docker compose version
```

### Configure environment

From the project root:

```bash
cd /Users/rajib/Downloads/offer-platform
cp .env.example .env
```

Edit `.env` and replace at minimum:

- `SECRET_KEY` with a long random value.
- `POSTGRES_PASSWORD` with a strong database password.
- The password inside `DATABASE_URL` with the same value.

For local Docker testing, these values can remain:

```dotenv
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://localhost
VITE_API_URL=/api
VITE_GOOGLE_MAPS_API_KEY=
SECURE_SSL_REDIRECT=False
SECURE_HSTS_SECONDS=0
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
BACKEND_PORT=8000

DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_EMAIL=admin@offerki.local
DJANGO_SUPERUSER_PASSWORD=choose-a-local-admin-password
DJANGO_SUPERUSER_SYNC_PASSWORD=True
```

`DJANGO_SUPERUSER_SYNC_PASSWORD=True` makes container startup reconcile the database account with the configured password. Set it to `False` after access is established if administrators should change their password inside Django instead.

### Google Maps location names

OfferKi uses browser geolocation for coordinates and the Google Maps JavaScript API Geocoder to turn them into a location name without displaying a map. Create a browser API key, enable the Maps JavaScript API and Geocoding API, restrict the key to the production domain and local development origins, then set:

```dotenv
VITE_GOOGLE_MAPS_API_KEY=your-restricted-browser-key
```

Rebuild the frontend after changing this value because Vite embeds it at build time:

```bash
docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build frontend nginx
```

If the key is blank, unavailable, or location permission is denied, the site falls back to the nearest marketplace city. Google documents client-side reverse geocoding at <https://developers.google.com/maps/documentation/javascript/examples/geocoding-reverse>.

Generate a Django secret key if desired:

```bash
python3 -c 'import secrets; print(secrets.token_urlsafe(64))'
```

### Build and start

```bash
docker compose -f docker-compose.yml -f docker-compose.local.yml build
docker compose -f docker-compose.yml -f docker-compose.local.yml up
```

Add `-d` to the final command to run in the background. Always include both Compose files for local Docker runs; the base file alone expects an external Traefik gateway.

URLs with the default ports:

- Frontend: `http://localhost/`
- Django API: `http://localhost/api/home/`
- Django admin: `http://localhost/admin/`
- Direct Gunicorn admin: `http://localhost:8000/admin/`
- Backend health check: `http://localhost/health/`

If port 80 is already in use, set `HTTP_PORT=8080` in `.env`. Then use `http://localhost:8080/`.

### Common Docker commands

```bash
# Follow all logs
docker compose -f docker-compose.yml -f docker-compose.local.yml logs -f

# Follow one service
docker compose -f docker-compose.yml -f docker-compose.local.yml logs -f backend

# Show container status
docker compose -f docker-compose.yml -f docker-compose.local.yml ps

# Stop and remove containers without deleting persistent data
docker compose -f docker-compose.yml -f docker-compose.local.yml down

# Restart all services
docker compose -f docker-compose.yml -f docker-compose.local.yml restart

# Start again
docker compose -f docker-compose.yml -f docker-compose.local.yml up -d
```

Do not run `docker compose down -v` unless you intentionally want to delete the PostgreSQL and static named volumes.

## Existing non-Docker development workflow

The original Mac workflow remains available and continues using SQLite:

```bash
./start_website.sh
```

Original development URLs:

- Vue development server: `http://localhost:5173/`
- Django development server/API: `http://localhost:8000/`
- Django admin: `http://localhost:8000/admin/`

The frontend API code defaults to `http://localhost:8000/api` when `VITE_API_URL` is not set. Docker production builds set it to `/api`.

## SQLite to PostgreSQL migration

The migration process never deletes `backend/db.sqlite3`.

### 1. Stop writes and back up SQLite

Stop local frontend/backend processes before exporting. Then run:

```bash
./scripts/export-sqlite.sh
```

This creates two timestamped files in `backups/`:

- An exact SQLite database copy.
- A portable Django JSON fixture containing users and application data.

Permissions, content types, sessions, and admin log entries are excluded because Django recreates the system records in PostgreSQL.

### 2. Start a fresh PostgreSQL environment

Configure `.env`, then:

```bash
docker compose build
docker compose up -d postgres backend
```

### 3. Import the fixture

Use the fixture path printed by the export script:

```bash
./scripts/import-postgres.sh /absolute/path/to/backups/sqlite-data-YYYYMMDD-HHMMSS.json
```

The importer:

1. Runs PostgreSQL migrations.
2. Copies the fixture into the backend container.
3. Loads users and application data.
4. Resets PostgreSQL sequences so new records receive unused IDs.

### 4. Verify before switching traffic

Check at least:

- Django admin login.
- `/api/home/` response.
- Seller login with the existing email/login code.
- Seller dashboard updates.
- Product creation, publishing, unpublishing, deletion, and CSV upload.
- Existing advertisements and site logo.
- Category filtering, search, nearest deals, and product comparison.

Keep the original SQLite database and export files until the PostgreSQL deployment has been verified and backed up.

## Ubuntu 24.04 VPS setup

The Docker packages below follow Docker's official Ubuntu repository instructions: <https://docs.docker.com/engine/install/ubuntu/>.

### 1. Prepare the server

```bash
sudo apt update
sudo apt install -y ca-certificates curl git ufw
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

sudo tee /etc/apt/sources.list.d/docker.sources >/dev/null <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
sudo docker run --rm hello-world
docker compose version
```

Optional non-root Docker access:

```bash
sudo usermod -aG docker "$USER"
```

Log out and back in before running Docker without `sudo`. Membership in the Docker group grants root-equivalent container control.

### 2. Firewall

Allow SSH before enabling UFW:

```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status
```

Docker-published ports can interact with firewall rules differently from ordinary host services. This Compose file publishes only ports 80 and 443 publicly. PostgreSQL remains internal, and Gunicorn is bound only to VPS loopback at `127.0.0.1:8000` for local diagnostics or SSH tunneling.

### 3. Clone and configure

The supplied folder currently has no `.git` history. Put it in a Git repository before using `git clone` on the VPS, or securely transfer the folder. Once hosted in Git:

```bash
git clone YOUR_REPOSITORY_URL offer-platform
cd offer-platform
cp .env.example .env
nano .env
```

Production `.env` example:

```dotenv
SECRET_KEY=GENERATE_A_LONG_RANDOM_VALUE
DEBUG=False
DATABASE_URL=postgresql://offerki:A_STRONG_DB_PASSWORD@postgres:5432/offerki
ALLOWED_HOSTS=example.com,www.example.com
CSRF_TRUSTED_ORIGINS=https://example.com,https://www.example.com
CORS_ALLOWED_ORIGINS=
SECURE_SSL_REDIRECT=False
SECURE_HSTS_SECONDS=0
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False

DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_EMAIL=admin@example.com
DJANGO_SUPERUSER_PASSWORD=USE_A_DIFFERENT_STRONG_PASSWORD
DJANGO_SUPERUSER_SYNC_PASSWORD=True

POSTGRES_DB=offerki
POSTGRES_USER=offerki
POSTGRES_PASSWORD=A_STRONG_DB_PASSWORD

VITE_API_URL=/api
GUNICORN_WORKERS=3
HTTP_PORT=80
HTTPS_PORT=443
BACKEND_PORT=8000
DOMAIN=example.com
```

Keep `SECURE_SSL_REDIRECT=False` until the first certificate is installed. Otherwise the ACME HTTP challenge and initial testing can be redirected before HTTPS is ready.

After HTTPS is enabled and verified, set `SECURE_SSL_REDIRECT=True`, `SESSION_COOKIE_SECURE=True`, and `CSRF_COOKIE_SECURE=True`, then recreate the backend container. Keep `DJANGO_SUPERUSER_SYNC_PASSWORD=True` only when the environment file should remain the authoritative admin password.

Protect the environment file:

```bash
chmod 600 .env
```

### 4. Build and deploy

```bash
docker compose build
docker compose up -d
docker compose ps
docker compose logs -f
```

The backend entrypoint automatically runs migrations and `collectstatic` before starting Gunicorn.

Create a Django administrator if one was not imported from SQLite:

```bash
docker compose exec backend python manage.py createsuperuser
```

## Domain and HTTPS

### 1. Point DNS to the VPS

At the DNS provider, create:

- `A` record for `example.com` pointing to the VPS IPv4 address.
- `A` record for `www.example.com` pointing to the same address.
- Optional `AAAA` records if IPv6 is configured correctly.

Wait until both names resolve to the VPS:

```bash
dig +short example.com
dig +short www.example.com
```

### 2. Request the Let's Encrypt certificate

The provided script uses Certbot's webroot method while the HTTP Nginx configuration remains active:

```bash
./scripts/request-certificate.sh example.com admin@example.com
```

### 3. Enable HTTPS

```bash
./scripts/enable-https.sh example.com
```

Then update `.env`:

```dotenv
SECURE_SSL_REDIRECT=True
SECURE_HSTS_SECONDS=31536000
CSRF_TRUSTED_ORIGINS=https://example.com,https://www.example.com
```

Apply the environment changes:

```bash
docker compose up -d --force-recreate backend
```

Verify `https://example.com/`, `https://example.com/api/home/`, and `https://example.com/admin/`.

### 4. Automatic certificate renewal

Certbot recommends regularly running `renew`; it only replaces certificates near expiry. Test manually:

```bash
./scripts/renew-certificates.sh
```

Add a root cron job:

```bash
sudo crontab -e
```

Example twice-daily renewal check:

```cron
17 2,14 * * * cd /srv/offer-platform && ./scripts/renew-certificates.sh >> /var/log/offerki-certbot.log 2>&1
```

## Persistent data

- PostgreSQL lives in the Docker named volume `offer-platform_postgres_data`.
- Django static output lives in `offer-platform_static_data` and can be regenerated with `collectstatic`.
- Uploaded media lives in the host directory `backend/media`, mounted into Django and Nginx. This preserves the existing logo and future uploads through rebuilds/restarts.
- Secrets live in `.env`, outside images and ignored by Git.

Container rebuilds and `docker compose down` do not delete this data. `docker compose down -v` deletes named volumes and must not be used during routine maintenance.

## Backup strategy

Run a database and media backup at least daily. Keep several local generations and copy encrypted backups to another machine or object-storage provider. A reasonable policy is:

- Daily backups retained for 14 days.
- Weekly backups retained for 8 weeks.
- Monthly backups retained for 12 months.
- Test a restore quarterly.

Create a backup:

```bash
./scripts/backup.sh
```

It produces timestamped `pg_dump` SQL and media tar files under `backups/`.

Example daily cron entry:

```cron
35 1 * * * cd /srv/offer-platform && ./scripts/backup.sh >> /var/log/offerki-backup.log 2>&1
```

The local `backups/` directory is not sufficient as the only copy. Transfer backups off the VPS after creation.

### Restore after failure

Start PostgreSQL first and ensure `.env` points to the correct database:

```bash
docker compose up -d postgres
./scripts/restore.sh /path/to/postgres-YYYYMMDD-HHMMSS.sql /path/to/media-YYYYMMDD-HHMMSS.tar.gz
docker compose up -d
```

The restore script asks for the exact confirmation word `RESTORE` because it replaces current PostgreSQL data. Verify the API, admin, seller login, media, and core flows afterward.

## Updates and maintenance

Before every production update:

```bash
./scripts/backup.sh
git pull
docker compose build
docker compose up -d
docker compose ps
docker compose logs --tail=100
```

The backend applies new migrations at startup. For a risky migration, test against a restored staging backup first.

Useful commands:

```bash
# Restart one service
docker compose restart backend

# Django system check
docker compose exec backend python manage.py check

# Production security check
docker compose exec backend python manage.py check --deploy

# Applied migrations
docker compose exec backend python manage.py showmigrations

# Open a Django shell
docker compose exec backend python manage.py shell

# PostgreSQL shell
docker compose exec postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"
```

## Final verification checklist

After the first deployment and every major update:

1. Frontend loads without browser console errors.
2. `/api/home/` returns JSON.
3. Search, filters, categories, nearest deals, and event sections work.
4. Product comparison opens and shows supplier offers.
5. Seller login accepts existing credentials.
6. Seller registration creates a pending seller.
7. Seller dashboard loads and enforces the existing seller token.
8. Add, edit, publish/unpublish, delete, and CSV upload work.
9. Django admin login works and models remain editable.
10. Advertisements and uploaded logo/media load through Nginx.
11. PostgreSQL data survives `docker compose restart` and `docker compose down` followed by `up -d`.
12. Backup files are created and a restore has been tested outside production.

## Common errors

### `port is already allocated`

Change `HTTP_PORT` or `HTTPS_PORT` in `.env`, or stop the service already using ports 80/443.

### Backend remains unhealthy

```bash
docker compose logs postgres
docker compose logs backend
```

Confirm the username, password, database name, and `DATABASE_URL` agree exactly.

### `DisallowedHost`

Add the requested hostname to `ALLOWED_HOSTS`, then recreate backend:

```bash
docker compose up -d --force-recreate backend
```

### Django admin returns CSRF errors

Add the exact public origin, including `https://`, to `CSRF_TRUSTED_ORIGINS`.

### Frontend calls `localhost:8000` in production

Confirm `VITE_API_URL=/api` in `.env`, then rebuild the frontend image:

```bash
docker compose build --no-cache frontend
docker compose up -d frontend nginx
```

### Static admin files return 404

```bash
docker compose exec backend python manage.py collectstatic --noinput
docker compose restart nginx
```

### Uploaded media is missing

Verify files exist under `backend/media` on the host and that both backend and Nginx mounts are present in `docker compose config`.

### Certificate request fails

Confirm DNS points to the VPS, port 80 is public, HTTP Nginx is running, and `http://example.com/.well-known/acme-challenge/` is reachable. Do not enable forced HTTPS before obtaining the initial certificate.

### Imported data causes duplicate primary keys

Use the provided `scripts/import-postgres.sh`; it resets PostgreSQL sequences after loading the fixture.
