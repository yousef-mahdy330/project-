import json
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import F
from django.http import FileResponse, JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods

from .models import Order, OrderItem, Product


@ensure_csrf_cookie
def page(request, name):
    return FileResponse(open(settings.BASE_DIR / f"{name}.html", "rb"), content_type="text/html")


def serialize(product):
    return {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "price": float(product.price),
        "category": product.category,
        "image": product.image,
        "rating": float(product.rating),
        "stock": product.stock,
        "specs": product.specifications,
    }


@require_GET
def product_list(request):
    products = Product.objects.filter(is_active=True).order_by("id")
    return JsonResponse([serialize(p) for p in products], safe=False)


@ensure_csrf_cookie
@require_http_methods(["GET", "POST"])
def cart(request):
    # The session stores only {product id: quantity}. Prices and stock always come from the database.
    saved = request.session.get("cart", {})

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            action = data["action"]
            if action == "clear":
                saved = {}
            else:
                key = str(int(data["id"]))
                quantity = int(data.get("quantity", 1))
                if action == "add":
                    saved[key] = saved.get(key, 0) + max(quantity, 1)
                elif action == "set":
                    saved[key] = quantity
                else:
                    return JsonResponse({"error": "Unknown action"}, status=400)
        except (ValueError, KeyError, TypeError):
            return JsonResponse({"error": "Invalid request"}, status=400)

    found = Product.objects.filter(is_active=True).in_bulk([int(k) for k in saved])
    items, kept = [], {}
    for key, quantity in saved.items():
        product = found.get(int(key))
        quantity = min(quantity, product.stock) if product else 0
        if quantity > 0:
            kept[key] = quantity
            items.append({**serialize(product), "quantity": quantity,
                          "line_total": float(product.price * quantity)})
    request.session["cart"] = kept

    return JsonResponse({
        "items": items,
        "count": sum(kept.values()),
        "subtotal": sum(item["line_total"] for item in items),
    })


@ensure_csrf_cookie
@require_http_methods(["POST"])
def checkout(request):
    try:
        data = json.loads(request.body)
        name = str(data.get("name", "")).strip()
        email = str(data.get("email", "")).strip()
        phone = str(data.get("phone", "")).strip()
        address = str(data.get("address", "")).strip()
    except (ValueError, AttributeError, TypeError):
        return JsonResponse({"error": "Please submit valid checkout details."}, status=400)

    try:
        validate_email(email)
    except ValidationError:
        email = ""
    if not name or len(name) > 200 or not email or len(email) > 254 or not phone or len(phone) > 30 or not address:
        return JsonResponse({"error": "Enter a valid name, email, phone number, and delivery address."}, status=400)

    saved = request.session.get("cart", {})
    if not saved:
        return JsonResponse({"error": "Your cart is empty."}, status=400)

    class StockUnavailable(Exception):
        pass

    try:
        with transaction.atomic():
            product_ids = [int(key) for key in saved]
            products = {
                product.pk: product
                for product in Product.objects.select_for_update().filter(
                    pk__in=product_ids, is_active=True
                )
            }
            lines = []
            subtotal = Decimal("0.00")
            for key, quantity in saved.items():
                product = products.get(int(key))
                quantity = int(quantity)
                if not product or quantity < 1 or quantity > product.stock:
                    raise StockUnavailable
                lines.append((product, quantity))
                subtotal += product.price * quantity

            shipping = Decimal("0.00") if subtotal >= Decimal("1000.00") else Decimal("50.00")
            for product, quantity in lines:
                updated = Product.objects.filter(
                    pk=product.pk, is_active=True, stock__gte=quantity
                ).update(stock=F("stock") - quantity)
                if not updated:
                    raise StockUnavailable
            order = Order.objects.create(
                customer_name=name,
                email=email,
                phone=phone,
                address=address,
                total_price=subtotal + shipping,
            )
            OrderItem.objects.bulk_create([
                OrderItem(order=order, product=product, product_name=product.name,
                          quantity=quantity, unit_price=product.price)
                for product, quantity in lines
            ])
    except StockUnavailable:
        return JsonResponse({"error": "A product in your cart is no longer available in the requested quantity. Please review your cart."}, status=409)
    except (ValueError, TypeError):
        return JsonResponse({"error": "Your cart contains invalid items. Please review it and try again."}, status=400)

    request.session["cart"] = {}
    return JsonResponse({
        "order_id": order.pk,
        "subtotal": float(subtotal),
        "shipping": float(shipping),
        "total": float(order.total_price),
    }, status=201)
