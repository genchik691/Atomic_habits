from datetime import time

import pytest
from rest_framework.test import APIClient

from habits.models import Habit
from users.models import User


@pytest.mark.django_db
class TestHabitAPI:
    @pytest.fixture
    def user(self):
        return User.objects.create_user(email="owner@test.com", password="pass12345")

    @pytest.fixture
    def other_user(self):
        return User.objects.create_user(email="other@test.com", password="pass12345")

    @pytest.fixture
    def client(self, user):
        c = APIClient()
        c.force_authenticate(user=user)
        return c

    def _payload(self, **kwargs):
        data = {
            "place": "Дом",
            "time": "08:00:00",
            "action": "Зарядка",
            "duration": 60,
            "periodicity": 1,
        }
        data.update(kwargs)
        return data

    @pytest.mark.django_db
    def test_public_habits_anonymous_access(self):
        other = User.objects.create_user(email="pub@test.com", password="pass12345")
        Habit.objects.create(
            user=other, place="Public", time=time(8),
            action="Public", duration=60, is_public=True,
        )
        client = APIClient()  # без force_authenticate — аноним
        response = client.get("/api/habits/public/")
        assert response.status_code == 200
        assert response.data["count"] == 1

    def test_create_habit(self, client, user):
        response = client.post("/api/habits/", self._payload(), format="json")
        assert response.status_code == 201
        assert Habit.objects.filter(user=user).count() == 1

    def test_list_only_own_habits(self, client, user, other_user):
        Habit.objects.create(user=user, place="A", time=time(8), action="A", duration=60)
        Habit.objects.create(user=other_user, place="B", time=time(9), action="B", duration=60)
        response = client.get("/api/habits/")
        assert response.status_code == 200
        assert response.data["count"] == 1

    def test_pagination_page_size_5(self, client, user):
        for i in range(7):
            Habit.objects.create(
                user=user, place=f"P{i}", time=time(8), action=f"A{i}", duration=60
            )
        response = client.get("/api/habits/")
        assert response.status_code == 200
        assert response.data["count"] == 7
        assert len(response.data["results"]) == 5
        assert response.data["next"] is not None

    def test_public_habits_visible_to_others(self, client, user, other_user):
        Habit.objects.create(
            user=other_user, place="Public", time=time(8),
            action="Public", duration=60, is_public=True,
        )
        response = client.get("/api/habits/public/")
        assert response.status_code == 200
        assert response.data["count"] == 1

    def test_cannot_edit_others_habit(self, client, other_user):
        habit = Habit.objects.create(
            user=other_user, place="X", time=time(8), action="X", duration=60,
        )
        response = client.patch(f"/api/habits/{habit.pk}/", {"action": "Hacked"}, format="json")
        assert response.status_code == 404  # объект не найден в queryset пользователя

    def test_cannot_delete_others_habit(self, client, other_user):
        habit = Habit.objects.create(
            user=other_user, place="X", time=time(8), action="X", duration=60,
        )
        response = client.delete(f"/api/habits/{habit.pk}/")
        assert response.status_code == 404

    def test_validation_error_reward_and_linked(self, client, user):
        pleasant = Habit.objects.create(
            user=user, place="A", time=time(7), action="Pleasant",
            duration=30, is_pleasant=True,
        )
        response = client.post(
            "/api/habits/",
            self._payload(reward="Торт", linked_habit=pleasant.pk),
            format="json",
        )
        assert response.status_code == 400

