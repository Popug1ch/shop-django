import json
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate, login, logout
from carts.models import Cart, CartItem
from orders.models import Order, OrderItem
from payment.models import Payment
from products.models import Category, Product, Tag

from .models import User
from .serializers import UserSerializer


class SignInView(APIView):
    def post(self, request):
        # Пытаемся получить данные из тела запроса (JSON)
        try:
            data = json.loads(request.body)
        except:
            data = request.data

        username = data.get("username")
        password = data.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            serializer = UserSerializer(user)
            return Response(serializer.data)
        return Response(
            {"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED
        )


class SignUpView(APIView):
    def post(self, request):
        # Аналогично, ожидаем JSON
        try:
            data = json.loads(request.body)
        except:
            data = request.data

        username = data.get("username")
        password = data.get("password")
        name = data.get("name")

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "Username already exists"}, status=status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=name.split()[0] if name else "",
            last_name=(
                " ".join(name.split()[1:]) if name and len(name.split()) > 1 else ""
            ),
        )
        login(request, user)
        return Response({"status": "ok"})


class SignOutView(APIView):
    def post(self, request):
        logout(request)
        return Response({"status": "ok"})


class ProfileView(APIView):
    def get(self, request):
        if not request.user.is_authenticated:
            return Response(
                {"error": "Not authenticated"}, status=status.HTTP_401_UNAUTHORIZED
            )
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    def post(self, request):
        if not request.user.is_authenticated:
            return Response(
                {"error": "Not authenticated"}, status=status.HTTP_401_UNAUTHORIZED
            )

        user = request.user
        # Данные приходят в JSON (request.data уже распарсит DRF)
        user.first_name = (
            request.data.get("fullName", "").split()[0]
            if request.data.get("fullName")
            else user.first_name
        )
        user.last_name = (
            " ".join(request.data.get("fullName", "").split()[1:])
            if request.data.get("fullName")
            else user.last_name
        )
        user.email = request.data.get("email", user.email)
        user.phone = request.data.get("phone", user.phone)
        user.save()

        serializer = UserSerializer(user)
        return Response(serializer.data)


class ProfilePasswordView(APIView):
    def post(self, request):
        if not request.user.is_authenticated:
            return Response(
                {"error": "Not authenticated"}, status=status.HTTP_401_UNAUTHORIZED
            )

        current = request.data.get("currentPassword")
        new = request.data.get("newPassword")

        if not request.user.check_password(current):
            return Response(
                {"error": "Current password is incorrect"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        request.user.set_password(new)
        request.user.save()
        return Response({"status": "ok"})


class ProfileAvatarView(APIView):
    def post(self, request):
        if not request.user.is_authenticated:
            return Response(
                {"error": "Not authenticated"}, status=status.HTTP_401_UNAUTHORIZED
            )

        if "avatar" in request.FILES:
            request.user.avatar = request.FILES["avatar"]
            request.user.save()

        serializer = UserSerializer(request.user)
        return Response(serializer.data)
