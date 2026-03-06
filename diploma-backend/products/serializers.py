from rest_framework import serializers
from .models import Category, Product, ProductImage, Tag, Review, Specification


class ImageSerializer(serializers.ModelSerializer):
    src = serializers.ImageField()

    class Meta:
        model = ProductImage
        fields = ["src", "alt"]


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]


class ReviewSerializer(serializers.ModelSerializer):
    date = serializers.DateTimeField(format="%Y-%m-%d %H:%M")

    class Meta:
        model = Review
        fields = ["author", "email", "text", "rate", "date"]


class SpecificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Specification
        fields = ["name", "value"]


class CatalogItemSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    subcategories = serializers.SerializerMethodField()
    is_featured = serializers.BooleanField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "title", "image", "subcategories", "is_featured"]

    def get_image(self, obj):
        if obj.image:
            return {"src": obj.image.url, "alt": obj.title}
        return None

    def get_subcategories(self, obj):
        return CatalogItemSerializer(obj.subcategories.all(), many=True).data


class ProductShortSerializer(serializers.ModelSerializer):
    category = serializers.IntegerField(source="category.id")
    images = ImageSerializer(many=True)
    tags = TagSerializer(many=True)
    reviews = serializers.IntegerField(source="reviews.count")
    freeDelivery = serializers.BooleanField()

    class Meta:
        model = Product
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
            "reviews",
            "rating",
        ]


class ProductFullSerializer(ProductShortSerializer):
    fullDescription = serializers.CharField()
    specifications = SpecificationSerializer(many=True)
    reviews = ReviewSerializer(many=True)
    tags = serializers.SerializerMethodField()  # переопределяем для выдачи списка ID

    class Meta(ProductShortSerializer.Meta):
        fields = ProductShortSerializer.Meta.fields + [
            "fullDescription",
            "specifications",
            "reviews",
        ]

    def get_tags(self, obj):
        return [tag.id for tag in obj.tags.all()]


class SaleItemSerializer(serializers.ModelSerializer):
    """Сериализатор для товаров со скидкой. Основан на модели Product."""

    id = serializers.IntegerField()
    price = serializers.DecimalField(max_digits=10, decimal_places=2)
    salePrice = serializers.SerializerMethodField()
    title = serializers.CharField()
    images = ImageSerializer(many=True)
    dateFrom = serializers.SerializerMethodField()
    dateTo = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ["id", "price", "salePrice", "dateFrom", "dateTo", "title", "images"]

    def get_salePrice(self, obj):
        # Если у товара есть скидка, возвращаем цену со скидкой, иначе обычную цену
        if hasattr(obj, "discount") and obj.discount:
            return obj.price * (1 - obj.discount / 100)
        return obj.price

    def get_dateFrom(self, obj):
        # Заглушка; при необходимости можно брать из связанной модели скидки
        return "05-08"

    def get_dateTo(self, obj):
        return "05-20"
