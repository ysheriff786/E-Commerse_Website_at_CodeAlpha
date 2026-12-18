# ShopSmart — E-commerce Storefront

A Django 5.2 + SQLite e-commerce app with a vanilla HTML/CSS/JS frontend. Products, cart, checkout (with a required delivery address), order history (with a 6-digit confirmation code per order), and order rejection by the owner.

## Apps

- `store` — product catalog, product detail, cart, home page, featured product stage.
- `accounts` — registration, login, logout.
- `orders` — order history, checkout, order rejection.

Django's built-in admin is enabled (`/admin/`).

## Tech

- Python / Django 5.2, SQLite
- HTML templates (Django template language) + CSS3 + vanilla JavaScript (no framework)
- Django migrations for schema

## Running locally

```bash
cd ecommerce
# create a virtualenv and install Django, or use the included venv
python manage.py migrate
python manage.py seed_products   # optional: creates/refreshes the demo catalog
python manage.py runserver
```

Then open the site (default: http://127.0.0.1:8000).

## Project layout

- `ecommerce/manage.py` — Django management entry point
- `ecommerce/ecommerce/` — project settings and root URLconf
- `ecommerce/store/` — catalog, cart, home, product detail (models, views, urls, admin, migrations, seed command)
- `ecommerce/accounts/` — auth views, forms, urls
- `ecommerce/orders/` — order views, urls, models, admin, migrations, tests
- `templates/` — Django templates (base, home, product detail, cart, checkout, orders, login, register, partials)
- `static/css/styles.css`, `static/js/app.js`, `static/img/favicon.svg` — styles, scripts, favicon

Tests: `python manage.py test` (from the `ecommerce` directory).
