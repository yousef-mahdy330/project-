from django.conf import settings
from django.urls import path, re_path
from django.views.static import serve

from . import views

urlpatterns = [
    path("api/products/", views.product_list),
    path("api/cart/", views.cart),
    path("api/checkout/", views.checkout),
    path("", views.page, {"name": "home"}),
    re_path(r"^(?P<name>home|about|contact|products|product|cart|checkout)\.html$", views.page),
    # Development only: serves just these three folders, never the project root
    *[
        re_path(rf"^{folder}/(?P<path>.*)$", serve, {"document_root": settings.BASE_DIR / folder})
        for folder in ("css", "js", "images")
    ],
]
