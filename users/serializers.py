from rest_framework import serializers

from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("id", "email", "password", "telegram_chat_id")

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class TelegramLinkSerializer(serializers.Serializer):
    telegram_chat_id = serializers.CharField(max_length=64)