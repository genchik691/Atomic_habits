import logging
from datetime import datetime, timedelta

from celery import shared_task
from django.utils import timezone

from telegram_bot.services import send_telegram_message

from .models import Habit

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_habit_reminders(self):
    """
    Проверяет привычки, которым пора отправить напоминание,
    и шлёт сообщение в Telegram.
    Запускается по расписанию (например, каждую минуту).
    """
    now = timezone.localtime()
    current_time = now.time().replace(second=0, microsecond=0)
    today = now.date()

    # Окно ±1 минута, чтобы не пропустить из-за задержек beat
    window_start = (datetime.combine(today, current_time) - timedelta(minutes=1)).time()
    window_end = (datetime.combine(today, current_time) + timedelta(minutes=1)).time()

    habits = Habit.objects.filter(
        time__gte=window_start,
        time__lte=window_end,
    ).select_related("user")

    sent = 0
    for habit in habits:
        chat_id = habit.user.telegram_chat_id
        if not chat_id:
            continue

        # Периодичность: отправляем, только если сегодня «день привычки»
        # (например, periodicity=2 — каждый второй день от даты создания)
        days_since_created = (today - habit.created_at.date()).days
        if days_since_created % habit.periodicity != 0:
            continue

        text = (
            f"🔔 <b>Напоминание</b>\n"
            f"Действие: {habit.action}\n"
            f"Место: {habit.place}\n"
            f"Время: {habit.time.strftime('%H:%M')}"
        )
        if habit.reward:
            text += f"\n🎁 Вознаграждение: {habit.reward}"
        if habit.linked_habit:
            text += f"\n😊 После: {habit.linked_habit.action}"

        if send_telegram_message(chat_id, text):
            sent += 1

    logger.info("Отправлено напоминаний: %s", sent)
    return sent
