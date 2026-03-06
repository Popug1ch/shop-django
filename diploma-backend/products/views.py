from rest_framework import viewsets, generics, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from django.contrib.auth import authenticate, login, logout

from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count

from carts.models import Cart, CartItem
from orders.models import Order, OrderItem
from payment.models import Payment
from .models import Category, Product, Tag

from .serializers import (
    CatalogItemSerializer,
    ProductShortSerializer,
    ProductFullSerializer,
    SaleItemSerializer,
    TagSerializer,
    ReviewSerializer,
)

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class CatalogPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "limit"
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response(
            {
                "items": data,
                "currentPage": self.page.number,
                "lastPage": self.page.paginator.num_pages,
            }
        )


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.filter(parent=None)
    serializer_class = CatalogItemSerializer


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductShortSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["category", "freeDelivery"]
    search_fields = ["title", "description"]
    ordering_fields = ["price", "date", "reviews__count", "purchases_count"]
    ordering = ["-date"]

    def get_queryset(self):
        queryset = super().get_queryset()

        # Фильтр по наличию
        available = self.request.query_params.get("filter[available]")
        if available == "true":
            queryset = queryset.filter(count__gt=0)

        # Фильтр по цене
        min_price = self.request.query_params.get("filter[minPrice]")
        max_price = self.request.query_params.get("filter[maxPrice]")
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        # Фильтр по тегам
        tags = self.request.query_params.getlist("tags[]")
        if tags:
            queryset = queryset.filter(tags__id__in=tags).distinct()

        # Оптимизация: подгружаем изображения и теги для списка
        return queryset.prefetch_related("images", "tags")

    def retrieve(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            # Оптимизация: загружаем все связанные данные
            instance = Product.objects.prefetch_related(
                "images", "tags", "reviews", "specifications"
            ).get(pk=instance.pk)
            serializer = ProductFullSerializer(instance)
            return Response(serializer.data)
        except Exception as e:
            import traceback

            return Response(
                {"error": str(e), "traceback": traceback.format_exc()}, status=500
            )

    @action(detail=True, methods=["post"])
    def review(self, request, pk=None):
        product = self.get_object()
        serializer = ReviewSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(product=product)
            return Response(ReviewSerializer(product.reviews.all(), many=True).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CatalogView(generics.ListAPIView):
    serializer_class = ProductShortSerializer
    pagination_class = CatalogPagination  # <-- добавьте эту строку
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["category", "freeDelivery"]
    search_fields = ["title", "description"]
    ordering_fields = ["price", "date", "reviews__count", "purchases_count"]

    def get_queryset(self):
        queryset = Product.objects.all().prefetch_related("images", "tags")

        # Обработка параметров фильтрации
        name = self.request.query_params.get("filter[name]")
        min_price = self.request.query_params.get("filter[minPrice]")
        max_price = self.request.query_params.get("filter[maxPrice]")
        free_delivery = self.request.query_params.get("filter[freeDelivery]")
        available = self.request.query_params.get("filter[available]")
        category = self.request.query_params.get("category")
        tags = self.request.query_params.getlist("tags[]")

        if name:
            queryset = queryset.filter(title__icontains=name)
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        if free_delivery == "true":
            queryset = queryset.filter(freeDelivery=True)
        if available == "true":
            queryset = queryset.filter(count__gt=0)
        if category:
            queryset = queryset.filter(category_id=category)
        if tags:
            queryset = queryset.filter(tags__id__in=tags).distinct()

        # Сортировка
        sort = self.request.query_params.get("sort", "date")
        sort_type = self.request.query_params.get("sortType", "dec")

        if sort == "price":
            order_by = "price" if sort_type == "inc" else "-price"
        elif sort == "rating":
            order_by = "-rating"  # всегда по убыванию
        elif sort == "reviews":
            queryset = queryset.annotate(reviews_count=Count("reviews"))
            order_by = "reviews_count" if sort_type == "inc" else "-reviews_count"
        else:  # date
            order_by = "date" if sort_type == "inc" else "-date"

        return queryset.order_by(order_by)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class PopularProductsView(generics.ListAPIView):
    serializer_class = ProductShortSerializer
    queryset = Product.objects.filter(is_popular=True).order_by(
        "sort_index", "-purchases_count"
    )[:8]
    pagination_class = None


class LimitedProductsView(generics.ListAPIView):
    serializer_class = ProductShortSerializer
    queryset = Product.objects.filter(is_limited=True)[:16]
    pagination_class = None


class BannersView(generics.ListAPIView):
    serializer_class = ProductShortSerializer
    queryset = Product.objects.all().order_by("-date")[:5]
    pagination_class = None


class SalesView(generics.ListAPIView):
    serializer_class = SaleItemSerializer
    queryset = Product.objects.filter(discount__gt=0).order_by("-date")
    pagination_class = None


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        category_id = self.request.query_params.get("category")
        if category_id:
            queryset = queryset.filter(products__category_id=category_id).distinct()
        return queryset
