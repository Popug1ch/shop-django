from django.contrib import admin
from .models import Category, Product, ProductImage, Tag, Review, Specification


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class SubcategoryInline(admin.TabularInline):
    model = Category
    fk_name = "parent"
    extra = 1
    verbose_name = "Подкатегория"
    verbose_name_plural = "Подкатегории"


@admin.action(description="Архивировать выбранные товары")
def archive_products(modeladmin, request, queryset):
    queryset.update(is_active=False)


@admin.action(description="Восстановить выбранные товары")
def restore_products(modeladmin, request, queryset):
    queryset.update(is_active=True)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "parent", "is_active", "is_featured")
    list_filter = ("is_active", "is_featured")
    search_fields = ("title",)
    inlines = [SubcategoryInline]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "price",
        "count",
        "is_popular",
        "is_limited",
        "is_active",
    )
    list_filter = ("category", "tags", "is_active")
    search_fields = ("title", "description")
    filter_horizontal = ("tags",)
    inlines = [ProductImageInline]
    actions = [archive_products, restore_products]


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "src")


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("id", "name")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "author", "rate", "date")
    list_filter = ("rate",)


@admin.register(Specification)
class SpecificationAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "name", "value")
