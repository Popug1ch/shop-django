from django.db import models
from orders.models import Order

# Create your models here.


class Payment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    number = models.CharField(max_length=16)
    name = models.CharField(max_length=200, blank=True)
    month = models.CharField(max_length=2, blank=True)
    year = models.CharField(max_length=4, blank=True)
    code = models.CharField(max_length=3, blank=True)
    status = models.CharField(max_length=20, default="pending")
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
