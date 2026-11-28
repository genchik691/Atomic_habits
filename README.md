# Atomic Habits Tracker (Курсовая работа)

Бэкенд-часть SPA веб-приложения для трекинга полезных привычек, вдохновлённого книгой Джеймса Клира «Атомные привычки».

## 🛠 Технологии
- **Backend:** Django, Django REST Framework (DRF)
- **Асинхронность:** Celery, Redis
- **Бот:** Telegram Bot API (aiogram или python-telegram-bot)
- **Документация:** drf-spectacular (Swagger/OpenAPI)
- **Безопасность:** JWT (SimpleJWT), CORS (django-cors-headers)

## 📋 Реализованный функционал (Чек-лист задания)
- [ ] **Модель `Habit`:** Все поля согласно заданию (место, время, действие, признак приятной, связанная привычка, периодичность, вознаграждение, время на выполнение, публичность).
- [ ] **Валидаторы:** 
  - Исключение одновременного выбора связанной привычки и вознаграждения.
  - Время выполнения ≤ 120 секунд.
  - Связанная привычка только с признаком приятной.
  - У приятной привычки нет вознаграждения/связанной.
  - Периодичность не реже 1 раза в 7 дней.
- [ ] **Права доступа:** Пользователь видит/редактирует только свои привычки. Публичные — только чтение.
- [ ] **Пагинация:** 5 привычек на страницу (LimitOffsetPagination).
- [ ] **Эндпоинты:** Регистрация, авторизация, CRUD привычек, список публичных.
- [ ] **Интеграция с Telegram:** Бот отправляет напоминания по расписанию.
- [ ] **Celery:** Задачи по расписанию для отправки уведомлений.
- [ ] **Покрытие тестами:** ≥ 80%.
- [ ] **Документация:** Swagger UI доступен по `/api/docs/`.

## 🚀 Запуск проекта (локально)

1. **Клонирование и окружение:**
   ```bash
   git clone <your-repo-url>
   cd atomic-habits-tracker
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/Mac:
   source .venv/bin/activate
   pip install -r requirements.txt
Переменные окружения:
Скопируйте .env.template в .env и заполните:

env
SECRET_KEY=your-secret-key
DEBUG=True
REDIS_URL=redis://localhost:6379/0
TELEGRAM_BOT_TOKEN=your-token
Миграции и запуск:

``` bash
python manage.py migrate
python manage.py runserver
Celery (в отдельных терминалах):
```
```bash
celery -A config worker -l info --pool=solo  # Windows
celery -A config beat -l info
```
## 📚 Документация API
После запуска сервера документация доступна по адресам:

Swagger UI: http://127.0.0.1:8000/api/docs/

Redoc: http://127.0.0.1:8000/api/redoc/

## 🔒 Безопасность (перед релизом)
- □ DEBUG = False в production.
- □ CORS_ALLOWED_ORIGINS содержит только доверенные домены (не *).
- □ JWT-токены передаются в заголовке Authorization.
- □ Секреты вынесены в .env (не в коде).
- □ Настроен CSRF_TRUSTED_ORIGINS для админки.


---

### 2. Закрытие уязвимостей (Security Checklist)

Чтобы «закрыть все уязвимости до релиза», начните с этих настроек в `settings.py`. Они критичны для курсовой, так как проверяются в критериях приёмки.

**CORS (Критерий приёмки):**
Не используйте `CORS_ALLOW_ALL_ORIGINS = True`. Это дыра. Настройте строго по доменам.
```python
# settings.py
INSTALLED_APPS = [
    # ...
    "corsheaders",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # Должен быть выше CommonMiddleware!
    "django.middleware.common.CommonMiddleware",
    # ...
]

# Разрешаем только ваш фронтенд (пример)
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",  # Для разработки
    "https://your-frontend-domain.com",  # Для продакшена
]
# Если фронтенд шлёт куки (сессии), нужно True, для JWT обычно False
CORS_ALLOW_CREDENTIALS = False 
Важно: неправильный порядок middleware — частая ошибка, из-за которой CORS не работает .

Пагинация (Критерий приёмки):
В задании требуется limit/offset. Настройте глобально:

python
REST_FRAMEWORK = {
    # ...
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.LimitOffsetPagination',
    'PAGE_SIZE': 5,  # Ровно 5 привычек на страницу
}
LimitOffsetPagination даст в ответе поля count, next, previous, results .