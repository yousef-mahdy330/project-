
import json
from decimal import Decimal

from django.test import TestCase

from .models import Product, Order, OrderItem


class StoreAPITests(TestCase):

    # Create a sample product before every test.
    def setUp(self):
        self.product = Product.objects.create(
            name="Laptop",
            description="Test laptop",
            price=Decimal("800.00"),
            category="Electronics",
            image="laptop.jpg",
            rating=Decimal("4.5"),
            stock=10,
            specifications=["16GB RAM", "512GB SSD"],
            is_active=True,
        )

    # Helper function for sending JSON POST requests.
    def post_json(self, url, data):
        return self.client.post(
            url,
            data=json.dumps(data),
            content_type="application/json",
        )

    # Helper function for setting the shopping cart session.
    def set_cart(self, cart):
        session = self.client.session
        session["cart"] = cart
        session.save()

    # --------------------------------------------------
    # PRODUCT TESTS
    # --------------------------------------------------

    # 1. Check that only active products are returned.
    def test_product_list_returns_active_products(self):
        Product.objects.create(
            name="Inactive Product",
            price=Decimal("100.00"),
            stock=5,
            is_active=False,
        )

        response = self.client.get("/api/products/")

        self.assertEqual(response.status_code, 200)

        products = response.json()
        product_names = [product["name"] for product in products]

        self.assertIn("Laptop", product_names)
        self.assertNotIn("Inactive Product", product_names)

    # 11. Check that product information is correctly returned.
    def test_product_list_returns_serialized_product_details(self):
        response = self.client.get("/api/products/")

        self.assertEqual(response.status_code, 200)

        products = response.json()

        product = next(
            item for item in products
            if item["id"] == self.product.id
        )

        self.assertEqual(product["name"], "Laptop")
        self.assertEqual(product["description"], "Test laptop")
        self.assertEqual(product["price"], 800.0)
        self.assertEqual(product["category"], "Electronics")
        self.assertEqual(product["stock"], 10)
        self.assertEqual(product["rating"], 4.5)

    # 12. Check that the product endpoint rejects POST requests.
    def test_product_list_rejects_post_method(self):
        response = self.client.post("/api/products/")

        self.assertEqual(response.status_code, 405)

    # --------------------------------------------------
    # CART TESTS
    # --------------------------------------------------

    # 2. Check that a product can be added to the cart.
    def test_add_product_to_cart(self):
        response = self.post_json("/api/cart/", {
            "action": "add",
            "id": self.product.id,
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)

    # 3. Check that the quantity of a cart item can be changed.
    def test_set_cart_quantity(self):
        self.set_cart({str(self.product.id): 2})

        response = self.post_json("/api/cart/", {
            "action": "set",
            "id": self.product.id,
            "quantity": 5,
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 5)

    # 4. Check that the cart can be cleared.
    def test_clear_cart(self):
        self.set_cart({str(self.product.id): 3})

        response = self.post_json("/api/cart/", {
            "action": "clear",
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 0)

    # 5. Check that cart quantity cannot exceed available stock.
    def test_cart_quantity_cannot_exceed_stock(self):
        self.set_cart({str(self.product.id): 20})

        response = self.client.get("/api/cart/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 10)

    # 13. Check that an empty cart returns zero items.
    def test_empty_cart_returns_zero_items(self):
        response = self.client.get("/api/cart/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 0)
        self.assertEqual(response.json()["subtotal"], 0)

    # 14. Check that adding the same product twice increases its quantity.
    def test_adding_same_product_twice_accumulates_quantity(self):
        self.post_json("/api/cart/", {
            "action": "add",
            "id": self.product.id,
        })

        response = self.post_json("/api/cart/", {
            "action": "add",
            "id": self.product.id,
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 2)

    # 15. Check that setting quantity to zero removes the product.
    def test_setting_quantity_to_zero_removes_product(self):
        self.set_cart({str(self.product.id): 2})

        response = self.post_json("/api/cart/", {
            "action": "set",
            "id": self.product.id,
            "quantity": 0,
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 0)

    # 16. Check that inactive products are removed from the cart.
    def test_cart_removes_inactive_products(self):
        self.product.is_active = False
        self.product.save()

        self.set_cart({str(self.product.id): 2})

        response = self.client.get("/api/cart/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 0)

    # 17. Check that products that no longer exist are removed.
    def test_cart_removes_nonexistent_products(self):
        self.set_cart({"999999": 2})

        response = self.client.get("/api/cart/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 0)

    # 18. Check that unknown cart actions are rejected.
    def test_cart_rejects_unknown_action(self):
        response = self.post_json("/api/cart/", {
            "action": "unknown",
        })

        self.assertEqual(response.status_code, 400)

    # 19. Check that malformed JSON is rejected.
    def test_cart_rejects_malformed_json(self):
        response = self.client.post(
            "/api/cart/",
            data="{invalid json}",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

    # 20. Check that adding a product without its ID is rejected.
    def test_cart_rejects_missing_product_id(self):
        response = self.post_json("/api/cart/", {
            "action": "add",
        })

        self.assertEqual(response.status_code, 400)

    # 21. Check that an invalid product ID is rejected.
    def test_cart_rejects_invalid_product_id(self):
        response = self.post_json("/api/cart/", {
            "action": "add",
            "id": "invalid",
        })

        self.assertEqual(response.status_code, 400)

    # 22. Check that unsupported HTTP methods are rejected.
    def test_cart_rejects_put_method(self):
        response = self.client.put("/api/cart/")

        self.assertEqual(response.status_code, 405)

    # --------------------------------------------------
    # CHECKOUT TESTS
    # --------------------------------------------------

    # 6. Check that checkout cannot proceed with an empty cart.
    def test_checkout_rejects_empty_cart(self):
        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 400)

    # 7. Check that checkout rejects an invalid email address.
    def test_checkout_rejects_invalid_email(self):
        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "invalid-email",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 400)

    # 8. Check that a successful order includes the shipping fee.
    def test_successful_checkout_with_shipping_fee(self):
        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["subtotal"], 800.0)
        self.assertEqual(response.json()["shipping"], 50.0)
        self.assertEqual(response.json()["total"], 850.0)

    # 9. Check that orders of 1000 or more receive free shipping.
    def test_checkout_has_free_shipping_at_1000(self):
        self.product.price = Decimal("1000.00")
        self.product.save()

        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["shipping"], 0.0)
        self.assertEqual(response.json()["total"], 1000.0)

    # 10. Check that checkout rejects orders with insufficient stock.
    def test_checkout_rejects_unavailable_stock(self):
        self.set_cart({str(self.product.id): 20})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 409)

    # 23. Check that checkout rejects malformed JSON.
    def test_checkout_rejects_malformed_json(self):
        response = self.client.post(
            "/api/checkout/",
            data="{invalid json}",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

    # 24. Check that checkout requires the customer's name.
    def test_checkout_rejects_missing_name(self):
        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 400)

    # 25. Check that checkout requires the customer's phone number.
    def test_checkout_rejects_missing_phone(self):
        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 400)

    # 26. Check that checkout requires a delivery address.
    def test_checkout_rejects_missing_address(self):
        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
        })

        self.assertEqual(response.status_code, 400)

    # 27. Check that names longer than the allowed limit are rejected.
    def test_checkout_rejects_name_over_200_characters(self):
        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "A" * 201,
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 400)

    # 28. Check that phone numbers longer than the allowed limit are rejected.
    def test_checkout_rejects_phone_over_30_characters(self):
        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "1" * 31,
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 400)

    # 29. Check that an order can contain multiple different products.
    def test_successful_checkout_with_multiple_products(self):
        second_product = Product.objects.create(
            name="Mouse",
            price=Decimal("300.00"),
            stock=5,
            is_active=True,
        )

        self.set_cart({
            str(self.product.id): 1,
            str(second_product.id): 1,
        })

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["subtotal"], 1100.0)
        self.assertEqual(response.json()["shipping"], 0.0)

        order = Order.objects.get(id=response.json()["order_id"])
        self.assertEqual(order.items.count(), 2)

    # 30. Check that inactive products cannot be purchased.
    def test_checkout_rejects_inactive_product(self):
        self.product.is_active = False
        self.product.save()

        self.set_cart({str(self.product.id): 1})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 409)

    # 31. Check that checkout rejects a zero quantity.
    def test_checkout_rejects_zero_quantity(self):
        self.set_cart({str(self.product.id): 0})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 409)

    # 32. Check that checkout rejects a negative quantity.
    def test_checkout_rejects_negative_quantity(self):
        self.set_cart({str(self.product.id): -1})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 409)

    # 33. Check that checkout rejects invalid product IDs in the cart.
    def test_checkout_rejects_invalid_cart_product_id(self):
        self.set_cart({"invalid": 1})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 400)

    # 34. Check that a failed checkout does not clear the cart.
    def test_failed_checkout_preserves_cart(self):
        self.set_cart({str(self.product.id): 20})

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 409)

        cart = self.client.session.get("cart")
        self.assertEqual(cart[str(self.product.id)], 20)

    # 35. Check that an unavailable item prevents all stock changes.
    def test_checkout_does_not_decrement_stock_if_another_item_is_unavailable(self):
        second_product = Product.objects.create(
            name="Mouse",
            price=Decimal("300.00"),
            stock=1,
            is_active=True,
        )

        self.set_cart({
            str(self.product.id): 1,
            str(second_product.id): 5,
        })

        response = self.post_json("/api/checkout/", {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "01012345678",
            "address": "Cairo, Egypt",
        })

        self.assertEqual(response.status_code, 409)

        self.product.refresh_from_db()
        second_product.refresh_from_db()

        self.assertEqual(self.product.stock, 10)
        self.assertEqual(second_product.stock, 1)
