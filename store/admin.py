
from django.contrib import admin
from .models import Product, Order, OrderItem, ContactMessage


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name","price","category","stock","rating","is_active")
    list_filter = ("category","is_active")
    search_fields = ("name","description")
    list_editable = ("price","stock","is_active")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product_name","quantity","unit_price")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id","customer_name","email","phone","total_price","status","created_at")
    list_filter = ("status","created_at")
    search_fields = ("customer_name","email","phone")
    inlines = [OrderItemInline]


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name","email","subject","is_read","created_at")
    list_filter = ("is_read","created_at")
    search_fields = ("name","email","subject","message")
    readonly_fields = ("created_at",)
