# ecommerce_platform_django

A Django storefront project built as a personal learning project. It includes a product catalogue, product search, product variants, a session-based shopping cart, account registration with email activation, and an admin-managed inventory.

The starting point for this project was the [Django Complete Ecommerce tutorial](https://www.youtube.com/watch?v=HoTOlk79_iQ). The project has since been adapted and extended for learning.

## Features

- Browse products and view product details and images
- Search products by name, description, or category
- Add products and selected variants to a session-based cart
- Update quantities and remove cart items
- Place demo orders with a delivery address and demo payment or cash-on-delivery option
- Register, activate an account, log in, and log out
- Manage products, categories, images, sizes, and colours in Django admin
- SQLite database and console email backend for local development

<img width="1911" height="874" alt="image" src="https://github.com/user-attachments/assets/b105badd-01d8-420a-98fe-b1d97e3b5d8c" />
<img width="1882" height="973" alt="image" src="https://github.com/user-attachments/assets/6a5c9e50-559c-4810-82ab-81c20aa3361a" />

The checkout records demo orders but does not process real payments or collect card details.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

Admin: run `python manage.py createsuperuser`, then visit <http://127.0.0.1:8000/admin/>.

## Account activation

By default, activation links are printed in the server terminal. Register, open the link from the terminal in your browser, then log in. No external email service is needed for local development.

## Deploying to Render

The homepage lists products stored in the database; it does not read `products.json` directly. Migration `0006_seed_catalog` loads the bundled sample catalog when the database has no categories or products. Make sure your Render service runs `python manage.py migrate` as part of deployment. The products, prices, and add-to-bag buttons will then appear on the home page.

The seed runs only for an empty catalog, so it will not replace products you already manage in the admin panel. Keep the database persistent in production; Render's local filesystem can be temporary, so use a persistent database for catalog and order data.

## Project structure

```
ecommerce_platform_django/ Django project settings and URLs
accounts/            Registration, login and profile
products/            Product catalogue models and views
home/                Home page
base/                Shared abstract model and email helper
templates/           HTML templates
public/static/       CSS, JavaScript, images and uploads
```

## Technology

- Python 3.10+
- Django 5.2
- SQLite
- Bootstrap 4
