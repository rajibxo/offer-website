# Offer Platform

A Vue.js frontend and Django backend for a location-aware offers marketplace.

## Docker and VPS deployment

The project includes a production Docker environment with Vue, Django/Gunicorn, PostgreSQL, and Traefik routing. Local Docker runs add the included Nginx gateway overlay. See [`DEPLOYMENT.md`](DEPLOYMENT.md) for Mac testing, SQLite migration, Ubuntu deployment, HTTPS, backups, restores, maintenance, and troubleshooting.

Quick local Docker test:

```bash
cp .env.example .env
docker compose -f docker-compose.yml -f docker-compose.local.yml build
docker compose -f docker-compose.yml -f docker-compose.local.yml up
```

Then open `http://localhost/`. The original SQLite-based development workflow documented below remains available.

The implementation follows the requirements from `Steps on home page-Alex feedback.docx`:

- homepage advertisements
- logo area with main category navigation
- admin-controlled logo image
- top-right seller and user account entry points
- admin-controlled banner slider with clickable destination links
- category and subcategory browsing
- advanced filters for price, brand, discount, and city/location
- searchable offers
- nearest best deals
- holiday/event offer sections
- seller review workflow with pending/frozen/active states
- visible trust score, ratings, and comments
- seller dashboard/store controls for managing product information, prices, offers, discounts, and performance
- seller product management for adding, deleting, publishing, and unpublishing listings
- seller CSV upload for full product listings
- product comparison across suppliers

## Project Layout

```text
offer-platform/
  backend/    Django API and database models
  frontend/   Vue.js website
```

## Run After Restarting The Computer

The project is located at:

```text
/Users/rajib/Downloads/offer-platform
```

Easiest method:

1. Open Finder.
2. Go to `Downloads/offer-platform`.
3. Double-click `start_website.command`.
4. Keep the Terminal window open while using the website.
5. Open `http://localhost:5173/`.

Terminal method:

```bash
cd /Users/rajib/Downloads/offer-platform
./start_website.sh
```

This starts both the Django backend and Vue frontend, opens the website, and writes logs to:

```text
/Users/rajib/Downloads/offer-platform/logs/backend.log
/Users/rajib/Downloads/offer-platform/logs/frontend.log
```

Press `Ctrl+C` in that Terminal window to stop both servers.

Background method:

```bash
cd /Users/rajib/Downloads/offer-platform
./start_background.sh
```

This starts the website and returns your Terminal prompt. To stop it later:

```bash
cd /Users/rajib/Downloads/offer-platform
./stop_website.sh
```

## Run Manually In Two Terminals

If you prefer to run each server yourself, open two Terminal windows.

Backend:

```bash
cd /Users/rajib/Downloads/offer-platform
./start_backend.sh
```

Frontend:

```bash
cd /Users/rajib/Downloads/offer-platform
./start_frontend.sh
```

Then open `http://localhost:5173`.

The local Django admin is available at `http://localhost:8000/admin/`.

```text
Username: admin
Password: admin12345
```

If you open an `/api/...` URL directly, the browser will show raw JSON. That is normal: those URLs are for the Vue frontend to read.

## Troubleshooting

If `http://localhost:5173/` does not open:

1. Stop the server Terminal with `Ctrl+C`.
2. Run:

```bash
cd /Users/rajib/Downloads/offer-platform
./start_website.sh
```

If the backend says port `8000` or frontend says port `5173` is already in use, run:

```bash
(lsof -ti :8000; lsof -ti :5173) | sort -u | xargs -r kill
```

Then start again.

## Admin Banner Slider

The homepage banner slider uses `Advertisement` records in Django admin.

In admin, edit:

- `title`
- `subtitle`
- `image_url`
- `destination_url`
- `sort_order`
- `active`

Active advertisements appear in the slider on the right side of the homepage, ordered by `sort_order`.

## Logo

The homepage logo uses the `Site configuration` record in Django admin. The default seeded logo is the attached `ok.png`, stored at:

```text
backend/media/site/ok.png
```

To change it, open Django admin and edit `Site configurations`.

## Seller Login

Seller store controls are locked until a seller logs in from the top-right `Seller account` button.

Demo seller login:

```text
Email: nanjing@example.com
Login code: seller123
```

New sellers can open an account from the same seller account popup. New accounts start in `pending` status for manual review.

## Seller CSV Upload

Logged-in sellers can upload full product listings from the seller dashboard.

CSV columns:

```text
product_name, brand, category, subcategory, description, image_url, original_price, offer_price, discount_percent, city, event_name, active
```

Use `true` or `false` in the `active` column to publish or keep a listing unpublished.

## Editing Guide

See `CODE_GUIDE.md` for a plain-English explanation of what each file and major line/block does.
