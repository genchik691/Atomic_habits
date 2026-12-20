import pytest
from rest_framework.test import APIClient

from users.models import User


@pytest.mark.django_db
class TestAuth:
    def test_register(self):
        client = APIClient()
        response = client.post(
            "/api/users/register/",
            {"email": "new@test.com", "password": "strongpass123"},
            format="json",
        )
        assert response.status_code == 201
        assert User.objects.filter(email="new@test.com").exists()

    def test_login_returns_token(self):
        User.objects.create_user(email="u@test.com", password="pass12345")
        client = APIClient()
        response = client.post(
            "/api/users/token/",
            {"email": "u@test.com", "password": "pass12345"},
            format="json",
        )
        assert response.status_code == 200
        assert "access" in response.data
        assert "refresh" in response.data
