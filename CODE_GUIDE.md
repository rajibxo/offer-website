# Code Guide

This guide explains how the code is organized so you can edit it later without guessing where things live.

## Backend

### `backend/manage.py`

- `os.environ.setdefault(...)` tells Django which settings file to use.
- `execute_from_command_line(sys.argv)` lets commands like `migrate`, `runserver`, and `seed_data` work.

### `backend/config/settings.py`

- `BASE_DIR` points Django at the backend folder.
- `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` are basic Django runtime settings.
- `INSTALLED_APPS` enables Django’s built-in features plus the local `offers` app.
- `MIDDLEWARE` includes normal Django request handling plus `offers.middleware.SimpleCorsMiddleware`, which allows the Vue app to call the API during development.
- `DATABASES` uses SQLite so the project runs locally without extra database setup.
- `DEFAULT_AUTO_FIELD` chooses the default primary-key type for models.

### `backend/offers/models.py`

- `Category` stores top-level labels such as Electronics or Fashion.
- `SubCategory` belongs to a category and lets the homepage expand subcategories when clicked.
- `Seller` stores seller account status, trust score, verification badge, city, and coordinates.
- `Seller.email` and `Seller.login_code` provide the simple demo seller login used before store edits are allowed.
- `Product` stores full product listings, not only promotions.
- `Offer` stores seller-specific price, discount, event/holiday tag, and performance stats.
- `Review` lets ordinary users rate or flag sellers/products for misleading prices or discounts.
- `Advertisement` stores admin-controlled homepage banner slides, including image URL, destination link, active state, and sort order.
- `SiteConfiguration` stores the admin-controlled site name, tagline, and logo file.

### `backend/offers/views.py`

- `backend_portal` renders the human-friendly page at `http://localhost:8000/`.
- `home_data` returns the data needed to load the homepage in one request.
- `seller_login` checks seller email and login code, then returns a seller token and dashboard.
- `seller_register` creates a pending seller account from the seller popup.
- `offer_list` applies filters for search, price, brand, discount, city, category, subcategory, event, and location sorting.
- `product_detail` returns one product plus comparable offers from other sellers.
- `seller_dashboard` returns seller account status, products, offers, and sales metrics.
- `seller_status` lets an admin-style call change a seller between pending, active, frozen, or rejected.
- `seller_offer_update` lets a logged-in seller update product details plus offer price, original price, discount, city, event label, and active state.
- `seller_offer_create` adds a new product and seller offer from the seller dashboard.
- `seller_offer_delete` deletes the seller's offer/listing and removes the product if no other seller uses it.
- `seller_csv_upload` imports full seller listings from a CSV file.

### `backend/offers/management/commands/seed_data.py`

- Deletes old demo records.
- Creates sample categories, sellers, products, offers, ads, and reviews.
- Lets you quickly reset the local database with realistic marketplace data.

## Frontend

### `frontend/src/main.js`

- Imports Vue.
- Imports the root `App.vue` component.
- Imports global CSS.
- Mounts the app into the `#app` element in `index.html`.

### `frontend/src/services/api.js`

- `API_BASE` stores the Django API URL.
- `toQueryString` converts filter objects into URL query strings.
- `fetchJson` performs API calls and throws readable errors.
- The exported `api` object groups all backend calls in one place.
- `updateSellerOffer` saves seller store-control edits to Django.
- `sellerLogin` authenticates the simple seller login form and stores the seller token in the frontend session.
- `sellerRegister` creates a pending seller account and immediately returns that seller session.
- `createSellerOffer`, `deleteSellerOffer`, and `uploadSellerCsv` power the Manage products section.

### `frontend/src/App.vue`

- Holds app-wide state: homepage data, filters, selected product, selected seller, and loading/error flags.
- Loads homepage data when the app starts.
- Calls the backend whenever filters change.
- Passes data into smaller components.

### Vue Components

- `StorefrontTop.vue`: admin logo, account buttons, main category/subcategory navigation, and clickable banner slider.
- `AccountAccessModal.vue`: seller login form and user account placeholder.
- `AccountAccessModal.vue`: seller login, seller registration, and user account placeholder.
- `HeroSearch.vue`: homepage search bar and filter controls.
- `AdStrip.vue`: platform-owned advertisement cards.
- `CategoryBrowser.vue`: expandable category and subcategory browser.
- `BestDeals.vue`: best offer, nearest deals, and event/holiday deals.
- `OfferGrid.vue`: all visible offers after filtering.
- `ProductComparison.vue`: compares the same product across sellers.
- `SellerDashboard.vue`: seller account workflow, trusted badge, trust score, ratings, products, offers, sales performance, and editable store controls.
- `SellerDashboard.vue`: seller metrics, store controls, add-product form, CSV upload, publish/unpublish, and delete listing actions.

## Common Edits

- Add a new filter: update `filters` in `App.vue`, add the UI control in `HeroSearch.vue`, then read it in `offer_list` in `views.py`.
- Add a new seller status: update `SELLER_STATUSES` in `models.py` and adjust the status buttons in `SellerDashboard.vue`.
- Add more seed data: edit `seed_data.py`, then run `python manage.py seed_data`.
- Change the homepage banner: edit `Advertisement` records in Django admin.
- Change the homepage logo: edit `SiteConfiguration` in Django admin.
- Change seller demo credentials: edit `Seller.email` and `Seller.login_code` in Django admin or `seed_data.py`.
- Add a seller-editable field: add it to `editableOffers` in `SellerDashboard.vue`, send it through `updateSellerOffer` in `api.js`, and save it in `seller_offer_update` in `views.py`.
- Add/change CSV columns: update `create_seller_listing` and `seller_csv_upload` in `views.py`, then mirror any new fields in `SellerDashboard.vue`.
- Change the look: edit `frontend/src/styles.css`.
