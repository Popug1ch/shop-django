from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    fullName = serializers.CharField(source="get_full_name")
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["fullName", "email", "phone", "avatar"]

    def get_avatar(self, obj):
        if obj.avatar:
            return {"src": obj.avatar.url, "alt": f"{obj.username}'s avatar"}
        return None
