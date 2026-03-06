from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.contrib.auth import get_user_model
from .models import Order, OrderItem
from .serializers import OrderSerializer
from carts.views import BasketView

User = get_user_model()


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Order.objects.filter(user=user).order_by("-createdAt")
        return Order.objects.none()

    def create(self, request):
        basket_view = BasketView()
        cart = basket_view.get_cart(request)
        items = cart.items.all()

        if not items:
            return Response(
                {"error": "Cart is empty"}, status=status.HTTP_400_BAD_REQUEST
            )

        total = sum(item.price * item.count for item in items)

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            fullName="",
            email="",
            phone="",
            deliveryType="free",
            paymentType="online",
            totalCost=total,
            city="",
            address="",
            status="pending",
            payment_status="pending",
        )

        for item in items:
            OrderItem.objects.create(
                order=order, product=item.product, quantity=item.count, price=item.price
            )

        cart.items.all().delete()

        return Response({"orderId": order.id}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):
        order = self.get_object()
        data = request.data
        order.fullName = data.get("fullName", order.fullName)
        order.email = data.get("email", order.email)
        order.phone = data.get("phone", order.phone)
        order.deliveryType = data.get("deliveryType", order.deliveryType)
        order.paymentType = data.get("paymentType", order.paymentType)
        order.city = data.get("city", order.city)
        order.address = data.get("address", order.address)
        order.status = "confirmed"
        order.save()
        return Response({"status": "confirmed", "orderId": order.id})
