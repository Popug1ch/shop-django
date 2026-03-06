from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "fullName",
        "totalCost",
        "status",
        "payment_status",
        "createdAt",
    )
    list_filter = ("status", "payment_status", "deliveryType", "paymentType")
    search_fields = ("fullName", "email", "phone")
    inlines = [OrderItemInline]
    readonly_fields = ("createdAt",)
