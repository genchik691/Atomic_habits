from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Habit(models.Model):
    """Трекер полезных и приятных привычек."""

    PERIODICITY_CHOICES = [
        (1, "Ежедневно"),
        (2, "Раз в 2 дня"),
        (3, "Раз в 3 дня"),
        (4, "Раз в 4 дня"),
        (5, "Раз в 5 дней"),
        (6, "Раз в 6 дней"),
        (7, "Раз в неделю"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
    )
    place = models.CharField(max_length=255, verbose_name="Место")
    time = models.TimeField(verbose_name="Время выполнения")
    action = models.CharField(max_length=255, verbose_name="Действие")
    is_pleasant = models.BooleanField(
        default=False, verbose_name="Признак приятной привычки"
    )
    linked_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="linked_to",
        verbose_name="Связанная привычка",
        limit_choices_to={"is_pleasant": True},
    )
    periodicity = models.PositiveSmallIntegerField(
        choices=PERIODICITY_CHOICES,
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        verbose_name="Периодичность (в днях)",
    )
    reward = models.CharField(
        max_length=255, blank=True, default="", verbose_name="Вознаграждение"
    )
    duration = models.PositiveSmallIntegerField(
        validators=[MaxValueValidator(120)],
        verbose_name="Время на выполнение (сек)",
    )
    is_public = models.BooleanField(default=False, verbose_name="Признак публичности")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} в {self.time} ({self.user.email})"

    # ---------- Валидаторы ----------
    def save(self, *args, **kwargs):
        # Вызываем clean() при каждом сохранении, включая через API
        self.full_clean()
        super().save(*args, **kwargs)


    def clean(self):
        """Комплексная валидация полей согласно заданию."""
        errors = {}

        # 1. Нельзя одновременно указать связанную привычку и вознаграждение
        if self.linked_habit and self.reward:
            errors["linked_habit"] = (
                "Нельзя одновременно указать связанную привычку и вознаграждение."
            )

        # 2. Время выполнения ≤ 120 секунд
        if self.duration and self.duration > 120:
            errors["duration"] = "Время выполнения не должно превышать 120 секунд."

        # 3. Связанная привычка должна быть приятной
        if self.linked_habit and not self.linked_habit.is_pleasant:
            errors["linked_habit"] = (
                "В связанные привычки можно выбирать только приятные привычки."
            )

        # 4. У приятной привычки не может быть вознаграждения или связанной
        if self.is_pleasant:
            if self.reward:
                errors["reward"] = "У приятной привычки не может быть вознаграждения."
            if self.linked_habit:
                errors["linked_habit"] = (
                    "У приятной привычки не может быть связанной привычки."
                )

        # 5. Нельзя выполнять привычку реже 1 раза в 7 дней
        if self.periodicity and self.periodicity > 7:
            errors["periodicity"] = (
                "Нельзя выполнять привычку реже 1 раза в 7 дней."
            )

        if errors:
            raise ValidationError(errors)
