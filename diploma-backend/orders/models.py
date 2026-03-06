from django.db import models
from django.contrib.auth import get_user_model
from products.models import Product

# Create your models here.

User = get_user_model()


class Order(models.Model):
    DELIVERY_CHOICES = [
        ("free", "Обычная доставка"),
        ("express", "Экспресс-доставка"),
    ]
    PAYMENT_CHOICES = [
        ("online", "Онлайн картой"),
        ("random", "Онлайн со случайного чужого счёта"),
    ]
    STATUS_CHOICES = [
        ("pending", "Ожидает оплаты"),
        ("paid", "Оплачен"),
        ("accepted", "Принят"),
        ("cancelled", "Отменён"),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="orders", null=True, blank=True
    )
    createdAt = models.DateTimeField(auto_now_add=True)
    fullName = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    deliveryType = models.CharField(
        max_length=20, choices=DELIVERY_CHOICES, default="free"
    )
    paymentType = models.CharField(
        max_length=20, choices=PAYMENT_CHOICES, default="online"
    )
    totalCost = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    city = models.CharField(max_length=100)
    address = models.TextField()
    payment_status = models.CharField(max_length=20, default="pending")
    error_message = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
