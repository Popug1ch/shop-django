from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet,
    ProductViewSet,
    TagViewSet,
    CatalogView,
    PopularProductsView,
    LimitedProductsView,
    BannersView,
    SalesView,
)

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("products", ProductViewSet)
router.register("tags", TagViewSet)

urlpatterns = [
    path("catalog/", CatalogView.as_view(), name="catalog"),
    path("products/popular/", PopularProductsView.as_view(), name="products-popular"),
    path("products/limited/", LimitedProductsView.as_view(), name="products-limited"),
    path("banners/", BannersView.as_view(), name="banners"),
    path("sales/", SalesView.as_view(), name="sales"),
    path("", include(router.urls)),
    path(
        "product/<int:pk>/",
        ProductViewSet.as_view({"get": "retrieve"}),
        name="product-detail-alias",
    ),
    path("product/<int:pk>", ProductViewSet.as_view({"get": "retrieve"})),
]
