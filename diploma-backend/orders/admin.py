from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price")


@admin.action(description="Архивировать выбранные заказы")
def archive_orders(modeladmin, request, queryset):
    queryset.update(is_active=False)


@admin.action(description="Восстановить выбранные заказы")
def restore_orders(modeladmin, request, queryset):
    queryset.update(is_active=True)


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
        "is_active",
    )
    list_filter = (
        "status",
        "payment_status",
        "deliveryType",
        "paymentType",
        "is_active",
    )
    search_fields = ("fullName", "email", "phone")
    inlines = [OrderItemInline]
    readonly_fields = ("createdAt",)
    actions = [archive_orders, restore_orders]
