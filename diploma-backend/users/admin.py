from django.contrib import admin
from .models import User


@admin.action(description="Архивировать выбранных пользователей")
def archive_users(modeladmin, request, queryset):
    queryset.update(is_active=False)


@admin.action(description="Восстановить выбранных пользователей")
def restore_users(modeladmin, request, queryset):
    queryset.update(is_active=True)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "username",
        "email",
        "first_name",
        "last_name",
        "phone",
        "is_active",
    )
    list_filter = ("is_active",)
    search_fields = ("username", "email")
    actions = [archive_users, restore_users]
