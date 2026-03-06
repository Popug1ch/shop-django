from rest_framework import serializers
from .models import CartItem
from products.serializers import ImageSerializer, TagSerializer


class OrderProductSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="product.id")
    category = serializers.IntegerField(source="product.category.id")
    price = serializers.DecimalField(
        source="product.price", max_digits=10, decimal_places=2
    )
    count = serializers.IntegerField()
    date = serializers.DateTimeField(source="product.date")
    title = serializers.CharField(source="product.title")
    description = serializers.CharField(source="product.description")
    freeDelivery = serializers.BooleanField(source="product.freeDelivery")
    images = ImageSerializer(source="product.images", many=True)
    tags = TagSerializer(source="product.tags", many=True)

    class Meta:
        model = CartItem
        fields = [
            "id",
            "category",
            "price",
            "count",
            "date",
            "title",
            "description",
            "freeDelivery",
            "images",
            "tags",
        ]
