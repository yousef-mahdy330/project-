# NileCart

NileCart is a demo e-commerce website built as a university project. It presents an online shopping experience for customers in Egypt, with a responsive storefront and a small Django backend.

Deployment URL: https://mohamed5722.pythonanywhere.com/

## Pages

- **Home** (`/` or `/home.html`) — hero section, store highlights, and featured products
- **Products** (`/products.html`) — browse the product catalog
- **Product details** (`/product.html`) — view an individual product
- **Cart** (`/cart.html`) — review, update, or clear the session cart
- **Checkout** (`/checkout.html`) — enter delivery details and place a cash-on-delivery order
- **About** (`/about.html`) — the store's mission and story
- **Contact** (`/contact.html`) — contact details and a client-side message form

## Features

- Responsive layouts with shared navigation
- Product catalog and product details loaded from the Django API
- Session-based cart with quantity and stock handling
- Checkout creates saved orders and order items, checks stock, then clears the cart
- Free delivery for orders of 1,000 EGP or more; otherwise delivery is 50 EGP
- Django admin management for products, orders, and contact messages
- Contact form validation and browser-side success feedback
- Home page animations and a basic chatbot interface

## Technology

- Python and Django
- SQLite
- HTML, CSS, and vanilla JavaScript

## Run locally

Python 3.10 or newer is recommended. From the project directory, install Django and initialize the database:

```powershell
python -m pip install Django
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in your browser. The initial migration seeds the product catalog.

To manage the catalog in Django admin, create an administrator account and sign in at <http://127.0.0.1:8000/admin/>:

```powershell
python manage.py createsuperuser
```

## API

- `GET /api/products/` returns active products.
- `GET /api/cart/` returns the current session cart.
- `POST /api/cart/` accepts JSON actions: `{"action":"add","id":1}`, `{"action":"set","id":1,"quantity":2}`, and `{"action":"clear"}`.
- `POST /api/checkout/` accepts JSON fields `name`, `email`, `phone`, and `address`; it validates the session cart and creates a cash-on-delivery order.
