from django.urls import path
from .views import OrderViewSet

urlpatterns = [
    path(
        "orders/",
        OrderViewSet.as_view({"get": "list", "post": "create"}),
        name="orders",
    ),
    path("orders", OrderViewSet.as_view({"get": "list", "post": "create"})),
    path(
        "orders/<int:pk>/",
        OrderViewSet.as_view({"get": "retrieve", "post": "confirm"}),
        name="order-detail",
    ),
    path(
        "orders/<int:pk>", OrderViewSet.as_view({"get": "retrieve", "post": "confirm"})
    ),
    path(
        "order/<int:pk>/", OrderViewSet.as_view({"get": "retrieve", "post": "confirm"})
    ),
    path(
        "order/<int:pk>", OrderViewSet.as_view({"get": "retrieve", "post": "confirm"})
    ),
]
