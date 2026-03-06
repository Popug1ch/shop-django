import random
import time
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from orders.models import Order
from .models import Payment


class PaymentView(APIView):
    def post(self, request):
        order_id = request.query_params.get("id")
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND
            )

        # Получаем данные из тела запроса
        data = request.data
        payment = Payment.objects.create(
            order=order,
            number=data.get("number", ""),
            name=data.get("name", ""),
            month=data.get("month", ""),
            year=data.get("year", ""),
            code=data.get("code", ""),
        )

        card_number = payment.number
        if len(card_number) >= 8:
            last_digit = int(card_number[-1])
            if last_digit % 2 == 0 and last_digit != 0:
                payment.status = "success"
                order.payment_status = "success"
                order.status = "paid"
            else:
                payment.status = "failed"
                payment.error_message = random.choice(
                    [
                        "Ошибка соединения",
                        "Недостаточно средств",
                        "Сервис временно недоступен",
                    ]
                )
                order.payment_status = "failed"
                order.error_message = payment.error_message
        else:
            payment.status = "failed"
            payment.error_message = "Неверный номер карты"
            order.payment_status = "failed"
            order.error_message = payment.error_message

        payment.save()
        order.save()

        # Имитация задержки (можно убрать)
        time.sleep(2)

        return Response({"status": payment.status})
