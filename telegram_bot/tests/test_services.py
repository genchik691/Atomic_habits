from unittest.mock import patch

import pytest
import requests
from django.test import override_settings

from telegram_bot.services import send_telegram_message


@pytest.mark.django_db
class TestTelegramService:
    @override_settings(TELEGRAM_BOT_TOKEN="test-token")
    @patch("telegram_bot.services.requests.post")
    def test_send_success(self, mock_post):
        mock_post.return_value.raise_for_status = lambda: None
        assert send_telegram_message("123", "hello") is True
        mock_post.assert_called_once()

    @override_settings(TELEGRAM_BOT_TOKEN="")
    def test_no_token(self):
        assert send_telegram_message("123", "hello") is False

    @override_settings(TELEGRAM_BOT_TOKEN="test-token")
    @patch("telegram_bot.services.requests.post", side_effect=requests.RequestException("boom"))
    def test_send_failure(self, mock_post):
        assert send_telegram_message("123", "hello") is False
