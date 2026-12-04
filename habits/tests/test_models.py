from datetime import time

import pytest
from django.core.exceptions import ValidationError

from habits.models import Habit
from users.models import User


@pytest.mark.django_db
class TestHabitValidators:
    @pytest.fixture
    def user(self):
        return User.objects.create_user(email="test@test.com", password="pass12345")

    def _make_habit(self, user, **kwargs):
        defaults = {
            "user": user,
            "place": "Дом",
            "time": time(8, 0),
            "action": "Зарядка",
            "duration": 60,
            "periodicity": 1,
        }
        defaults.update(kwargs)
        return Habit(**defaults)

    def test_valid_habit(self, user):
        habit = self._make_habit(user, reward="Кофе")
        habit.full_clean()  # не должно быть исключения

    def test_reward_and_linked_habit_conflict(self, user):
        pleasant = self._make_habit(user, is_pleasant=True, action="Ванна")
        pleasant.save()
        habit = self._make_habit(user, reward="Торт", linked_habit=pleasant)
        with pytest.raises(ValidationError) as exc:
            habit.full_clean()
        assert "linked_habit" in exc.value.message_dict

    def test_duration_over_120(self, user):
        habit = self._make_habit(user, duration=150)
        with pytest.raises(ValidationError) as exc:
            habit.full_clean()
        assert "duration" in exc.value.message_dict

    def test_linked_habit_must_be_pleasant(self, user):
        useful = self._make_habit(user, action="Полезная")
        useful.save()
        habit = self._make_habit(user, linked_habit=useful)
        with pytest.raises(ValidationError) as exc:
            habit.full_clean()
        assert "linked_habit" in exc.value.message_dict

    def test_pleasant_habit_no_reward(self, user):
        habit = self._make_habit(user, is_pleasant=True, reward="Торт")
        with pytest.raises(ValidationError) as exc:
            habit.full_clean()
        assert "reward" in exc.value.message_dict

    def test_pleasant_habit_no_linked(self, user):
        pleasant = self._make_habit(user, is_pleasant=True, action="Приятная")
        pleasant.save()
        habit = self._make_habit(user, is_pleasant=True, linked_habit=pleasant)
        with pytest.raises(ValidationError) as exc:
            habit.full_clean()
        assert "linked_habit" in exc.value.message_dict

    def test_periodicity_over_7(self, user):
        habit = self._make_habit(user, periodicity=8)
        with pytest.raises(ValidationError) as exc:
            habit.full_clean()
        assert "periodicity" in exc.value.message_dict
        