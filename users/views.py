from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RegisterSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class TelegramLinkView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        chat_id = request.data.get("telegram_chat_id")
        if not chat_id:
            return Response({"error": "telegram_chat_id обязателен"}, status=400)
        request.user.telegram_chat_id = chat_id
        request.user.save(update_fields=["telegram_chat_id"])
        return Response({"status": "ok", "telegram_chat_id": chat_id})
    