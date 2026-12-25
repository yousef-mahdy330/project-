# NileCart

NileCart is a demo-stage university project for an e-commerce website designed to provide an accessible and affordable online shopping experience for customers across Egypt.

This is a front-end prototype developed to demonstrate the website's layout, visual design, navigation, and basic user interactions.

## Pages

- **Home** - Hero section, store highlights, and featured benefits
- **About Us** - NileCart's mission, story, and values
- **Contact Us** - Contact details and an interactive message form

## Features

- Responsive page layouts
- Shared navigation bar
- Animated home-page sections
- Contact form validation
- Custom subject field for "Other" messages
- Client-side success and error feedback

## Technologies

- HTML5
- CSS3
- JavaScript

## Getting Started

```
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/. Run `python manage.py createsuperuser` to manage products at `/admin/`.

## Project Status

Demo-stage university project. Products and the cart are served by Django. Checkout, payments, accounts and saving contact messages are not implemented yet.
