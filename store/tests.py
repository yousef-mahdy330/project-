
import json
from decimal import Decimal

from django.test import TestCase

from .models import Product, Order, OrderItem


class StoreAPITests(TestCase):

    def setUp(self):
        self.product = Product.objects.create(
            name="Laptop",
            description="Test laptop",
            price=Decimal("800.00"),
            category="Electronics",
            stock=10,
            is_active=True,
        )

    def post_json(self, url, data):
        return self.client.post(
            url,
            data=json.dumps(data),
            content_type="application/json",
        )

    def set_cart(self, items):
        session = self.client.session
        session["cart"] = items
        session.save()

    # PRODUCT TESTS

    def test_product_list_returns_active_products(self):
        Product.objects.create(
            name="Inactive Product",
            description="Not available",
            price=Decimal("100.00"),
            category="Electronics",
            is_active=False,
        )

        response = self.client.get("/api/products/")

        self.assertEqual(response.status_code, 200)

        products = response.json()
        product_names = [product["name"] for product in products]

        self.assertIn("Laptop", product_names)
        self.assertNotIn("Inactive Product", product_names)

    # CART TESTS

    def test_add_product_to_cart(self):
        response = self.post_json("/api/cart/", {
            "action": "add",
            "id": self.product.id,
            "quantity": 2,
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 2)
        self.assertEqual(response.json()["subtotal"], 1600.00)

    def test_set_cart_quantity(self):
        self.set_cart({str(self.product.id): 2})

        response = self.post_json("/api/cart/", {
            "action": "set",
            "id": self.product.id,
            "quantity": 5,
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 5)

    def test_clear_cart(self):
        self.set_cart({str(self.product.id): 3})

        response = self.post_json("/api/cart/", {
            "action": "clear",
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 0)
        self.assertEqual(response.json()["items"], [])

    def test_cart_quantity_cannot_exceed_stock(self):
        self.set_cart({str(self.product.id): 20})

        response = self.client.get("/api/cart/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 10)

    # CHECKOUT TESTS

    def test_checkout_rejects_empty_cart(self):
        response = self.post_json("/api/checkout/", {
            "name": "John",
            "email": "john@example.com",
            "phone": "123456789",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)

    def test_checkout_rejects_invalid_email(self):
        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "John",
            "email": "invalid-email",
            "phone": "123456789",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)

    def test_successful_checkout_with_shipping_fee(self):
        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "John",
            "email": "john@example.com",
            "phone": "123456789",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["subtotal"], 800.00)
        self.assertEqual(response.json()["shipping"], 50.00)
        self.assertEqual(response.json()["total"], 850.00)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 9)

        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(OrderItem.objects.count(), 1)

        self.assertEqual(self.client.session["cart"], {})

    def test_checkout_has_free_shipping_at_1000(self):
        self.product.price = Decimal("1000.00")
        self.product.save()

        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "John",
            "email": "john@example.com",
            "phone": "123456789",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["shipping"], 0.00)
        self.assertEqual(response.json()["total"], 1000.00)

    def test_checkout_rejects_unavailable_stock(self):
        self.set_cart({str(self.product.id): 20})

        response = self.post_json("/api/checkout/", {
            "name": "John",
            "email": "john@example.com",
            "phone": "123456789",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 409)
        self.assertEqual(Order.objects.count(), 0)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 10)