from rest_framework import serializers

from .models import Habit


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор привычки с валидацией на уровне DRF."""

    class Meta:
        model = Habit
        fields = (
            "id", "user", "place", "time", "action", "is_pleasant",
            "linked_habit", "periodicity", "reward", "duration",
            "is_public", "created_at", "updated_at",
        )
        read_only_fields = ("id", "user", "created_at", "updated_at")

    def validate(self, attrs):
        """Зеркалим валидаторы модели на уровне DRF для понятных ошибок API."""
        # Для partial update (PATCH) объединяем с текущими значениями
        instance = getattr(self, "instance", None)
        def _get(field):
            return attrs.get(field, getattr(instance, field, None) if instance else None)

        linked_habit = _get("linked_habit")
        reward = _get("reward")
        is_pleasant = _get("is_pleasant")
        duration = _get("duration")
        periodicity = _get("periodicity")

        # 1. Нельзя одновременно связанную и вознаграждение
        if linked_habit and reward:
            raise serializers.ValidationError(
                "Нельзя одновременно указать связанную привычку и вознаграждение."
            )

        # 2. Время выполнения ≤ 120
        if duration and duration > 120:
            raise serializers.ValidationError(
                {"duration": "Время выполнения не должно превышать 120 секунд."}
            )

        # 3. Связанная должна быть приятной
        if linked_habit and not linked_habit.is_pleasant:
            raise serializers.ValidationError(
                {"linked_habit": "В связанные привычки можно выбирать только приятные привычки."}
            )

        # 4. У приятной нет вознаграждения и связанной
        if is_pleasant:
            if reward:
                raise serializers.ValidationError(
                    {"reward": "У приятной привычки не может быть вознаграждения."}
                )
            if linked_habit:
                raise serializers.ValidationError(
                    {"linked_habit": "У приятной привычки не может быть связанной привычки."}
                )

        # 5. Периодичность ≤ 7
        if periodicity and periodicity > 7:
            raise serializers.ValidationError(
                {"periodicity": "Нельзя выполнять привычку реже 1 раза в 7 дней."}
            )

        return attrs
    