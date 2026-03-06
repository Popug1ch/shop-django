from django.shortcuts import render
import time
import random

from rest_framework import viewsets, generics, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from django.contrib.auth import authenticate, login, logout

from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count

from .models import Cart, CartItem
from orders.models import Order, OrderItem
from payment.models import Payment
from products.models import Category, Product, Tag

from .serializers import (
    OrderProductSerializer,
)


# Create your views here.
class BasketView(APIView):
    # Для анонимных пользователей используем сессию (session_key)
    def get_cart(self, request):
        if request.user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(user=request.user)
        else:
            session_key = request.session.session_key
            if not session_key:
                request.session.create()
                session_key = request.session.session_key
            cart, _ = Cart.objects.get_or_create(session_key=session_key)
        return cart

    def get(self, request):
        cart = self.get_cart(request)
        items = cart.items.all()
        serializer = OrderProductSerializer(items, many=True)
        return Response(serializer.data)

    def post(self, request):
        cart = self.get_cart(request)
        product_id = request.data.get("id")
        count = request.data.get("count", 1)

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response(
                {"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND
            )

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={"price": product.price, "count": count},
        )
        if not created:
            item.count += count
            item.save()

        serializer = OrderProductSerializer(cart.items.all(), many=True)
        return Response(serializer.data)

    def delete(self, request):
        cart = self.get_cart(request)
        product_id = request.data.get("id")
        count = request.data.get("count")

        if product_id:
            items = cart.items.filter(product_id=product_id)
            if count:
                item = items.first()
                if item:
                    if item.count <= count:
                        item.delete()
                    else:
                        item.count -= count
                        item.save()
            else:
                items.delete()

        serializer = OrderProductSerializer(cart.items.all(), many=True)
        return Response(serializer.data)
