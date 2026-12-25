import json

from django.conf import settings
from django.http import FileResponse, JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods

from .models import Product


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
