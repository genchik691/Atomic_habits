# 🧠 Atomic Habits Tracker

> Бэкенд-часть SPA веб-приложения для трекинга полезных привычек, вдохновлённого книгой Джеймса Клира «Атомные привычки».

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2-092E20?style=flat-square&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/DRF-3.15-A30000?style=flat-square)](https://www.django-rest-framework.org/)
[![Celery](https://img.shields.io/badge/Celery-5.4-37814A?style=flat-square&logo=celery&logoColor=white)](https://docs.celeryq.dev/)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=flat-square&logo=redis&logoColor=white)](https://redis.io/)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=flat-square&logo=telegram&logoColor=white)](https://core.telegram.org/bots)
[![Tests](https://img.shields.io/badge/tests-19%20passed-brightgreen?style=flat-square)](https://github.com/<your-username>/Atomic_habits/actions)
[![Coverage](https://img.shields.io/badge/coverage-80%25+-yellowgreen?style=flat-square)](#-тесты)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)

---

## 📑 Оглавление

- [О проекте](#-о-проекте)
- [Технологии](#-технологии)
- [Функционал](#-функционал)
- [Архитектура](#-архитектура)
- [Быстрый старт](#-быстрый-старт)
- [Переменные окружения](#-переменные-окружения)
- [API и документация](#-api-и-документация)
- [Celery и Telegram](#-celery-и-telegram)
- [Тесты](#-тесты)
- [Структура проекта](#-структура-проекта)
- [Безопасность](#-безопасность)
- [Лицензия](#-лицензия)

---

## 📖 О проекте

Приложение позволяет пользователю создавать **полезные** и **приятные** привычки, привязывать их друг к другу, получать вознаграждение и напоминания в Telegram в нужное время.

Проект реализован в рамках курсовой работы по курсу **Django REST Framework**.

**Ключевые возможности:**

- 🔐 JWT-аутентификация (регистрация, вход, refresh токена)
- 🧩 CRUD привычек с валидацией бизнес-правил
- 🌍 Публичные привычки для вдохновения
- 📄 Пагинация (5 привычек на страницу)
- 🤖 Telegram-бот для напоминаний
- ⏰ Celery + Redis для отложенных задач
- 📚 Автодокументация (Swagger/Redoc)

---

## 🛠 Технологии

| Категория | Стек |
|---|---|
| **Backend** | Python 3.12+, Django 5.2, Django REST Framework |
| **Аутентификация** | `djangorestframework-simplejwt` |
| **Асинхронность** | Celery 5.4, Redis 7, `django-celery-beat` |
| **Бот** | Telegram Bot API (`requests`) |
| **Документация** | `drf-spectacular` (OpenAPI 3.0) |
| **Тестирование** | `pytest`, `pytest-django`, `pytest-cov` |
| **Качество кода** | `ruff` (PEP 8, isort, Django-style) |
| **CORS** | `django-cors-headers` |

---

## ✅ Функционал

### Модель `Habit`

| Поле | Тип | Описание |
|---|---|---|
| `user` | FK → `User` | Создатель привычки |
| `place` | `CharField(255)` | Место выполнения |
| `time` | `TimeField` | Время выполнения |
| `action` | `CharField(255)` | Действие |
| `is_pleasant` | `BooleanField` | Признак приятной привычки |
| `linked_habit` | FK → `Habit` | Связанная (только приятная) привычка |
| `periodicity` | `PositiveSmallIntegerField` | Периодичность (1–7 дней) |
| `reward` | `CharField(255)` | Вознаграждение |
| `duration` | `PositiveSmallIntegerField` | Время на выполнение (≤ 120 сек) |
| `is_public` | `BooleanField` | Признак публичности |
| `created_at` / `updated_at` | `DateTimeField` | Служебные поля |

### Валидаторы

- ❌ Нельзя одновременно указать `linked_habit` и `reward`
- ⏱ `duration` ≤ 120 секунд
- 🔗 В `linked_habit` — только приятные привычки
- 🎁 У приятной привычки нет `reward` и `linked_habit`
- 📅 `periodicity` ≤ 7 (нельзя реже 1 раза в неделю)

### Эндпоинты

| Метод | URL | Описание |
|---|---|---|
| `POST` | `/api/users/register/` | Регистрация |
| `POST` | `/api/users/token/` | Получить JWT |
| `POST` | `/api/users/token/refresh/` | Обновить JWT |
| `POST` | `/api/users/telegram/link/` | Привязать `telegram_chat_id` |
| `GET` | `/api/habits/` | Свои привычки (пагинация 5) |
| `POST` | `/api/habits/` | Создать привычку |
| `GET` | `/api/habits/{id}/` | Своя привычка |
| `PATCH` | `/api/habits/{id}/` | Редактировать (только владелец) |
| `DELETE` | `/api/habits/{id}/` | Удалить (только владелец) |
| `GET` | `/api/habits/public/` | Публичные привычки (только чтение) |

---

## 🏗 Архитектура
┌──────────────┐ HTTP ┌──────────────┐ ORM ┌──────────┐
│ Frontend │ ──────────────▶ │ Django + │ ─────────────▶ │ SQLite │
│ (SPA) │ ◀────────────── │ DRF │ ◀───────────── │ │
└──────────────┘ JSON, JWT └──────┬───────┘ └──────────┘
│
│ .delay()
▼
┌──────────────┐
│ Redis │
│ (broker) │
└──────┬───────┘
│
▼
┌──────────────┐ ┌──────────────┐
│ Celery │ ──▶ │ Telegram │
│ Worker │ │ Bot API │
└──────────────┘ └──────────────┘
▲
┌──────┴───────┐
│ Celery Beat │
│ (расписание) │
└──────────────┘

text

---

## 🚀 Быстрый старт

### 1. Клонирование

```bash
git clone https://github.com/<your-username>/Atomic_habits.git
cd Atomic_habits
```
2. Виртуальное окружение
``` bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```
3. Настройка .env
```bash
cp .env.template .env
Заполните значения (см. Переменные окружения).
```
4. Миграции и суперпользователь
```bash
python manage.py migrate
python manage.py createsuperuser
```
5. Запуск Redis
```bash
# Windows (скачайте с https://github.com/tporadowski/redis/releases):
redis-server.exe

# Linux/macOS:
redis-server

# или через Docker:
docker run -d -p 6379:6379 redis:7
Проверка: redis-cli ping → PONG
```
6. Django
```bash
python manage.py runserver
```
7. Celery (два отдельных терминала)
```bash
# Worker — Windows обязательно --pool=solo
celery -A config worker -l info --pool=solo

# Beat — расписание
celery -A config beat -l info
```
## 8. Открыть в браузере

### 🔧 Админка: http://127.0.0.1:8000/admin/

### 📘 Swagger: http://127.0.0.1:8000/api/docs/

###  📕 Redoc: http://127.0.0.1:8000/api/redoc/

## 🔐 Переменные окружения

### 📋 Сводная таблица

| Переменная | Значение | Где взять |
|:---|:---|:---|
| `SECRET_KEY` | `django-insecure-...` | `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DEBUG` | `True` / `False` | Для разработки — `True` |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost` | Через запятую |
| `REDIS_URL` | `redis://localhost:6379/0` | Локальный Redis |
| `TELEGRAM_BOT_TOKEN` | `123456:AAH...` | [@BotFather](https://t.me/BotFather) |
| `EMAIL_BACKEND` | `django.core.mail.backends.console.EmailBackend` | Консоль (dev) |
| `DEFAULT_FROM_EMAIL` | `noreply@atomic-habits.local` | Любой валидный email |

⚠️ Никогда не коммитьте .env — он должен быть в .gitignore.

## 📚 API и документация
После запуска сервера доступны:

- Интерфейс	URL
- Swagger UI	http://127.0.0.1:8000/api/docs/
- Redoc	http://127.0.0.1:8000/api/redoc/
- OpenAPI schema (JSON)	http://127.0.0.1:8000/api/schema/
- Аутентификация: JWT в заголовке Authorization: Bearer <access_token>.

Пример запроса:

```bash
curl -X POST http://127.0.0.1:8000/api/habits/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "place": "Дом",
    "time": "08:00",
    "action": "Зарядка",
    "duration": 60,
    "periodicity": 1,
    "reward": "Кофе"
  }'
```
## 🤖 Celery и Telegram
Создание бота:

- Найдите @BotFather в Telegram

- Отправьте /newbot, задайте имя и юзернейм (заканчивается на _bot)

- Скопируйте токен в TELEGRAM_BOT_TOKEN в .env

- Привязка chat_id
- Узнайте свой chat_id через @userinfobot

- Отправьте POST на /api/users/telegram/link/:

``` json
{"telegram_chat_id": "123456789"}
Расписание
Задача habits.tasks.send_habit_reminders запускается каждую минуту (настраивается в CELERY_BEAT_SCHEDULE). Она проверяет привычки, чьё время совпадает с текущим (±1 минута), и отправляет напоминание в Telegram.
```
## 🧪 Тесты
``` bash
# Все тесты
pytest -v

# С покрытием
pytest --cov=. --cov-report=term-missing

# HTML-отчёт (htmlcov/index.html)
pytest --cov=. --cov-report=html
Текущее состояние: ✅ 19 тестов, покрытие ≥ 80%.

Покрытые сценарии:

✅ Валидаторы модели (7 тестов)

✅ CRUD привычек через API

✅ Пагинация (limit/offset/count/results)

✅ Права доступа (чужие привычки → 404)

✅ Публичные привычки

✅ JWT-аутентификация

✅ Сервис Telegram (успех / ошибка / нет токена)
```
## 📁 Структура проекта
``` text
Atomic_habits/
├── config/                 # Django-проект (settings, urls, celery)
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
├── users/                  # Кастомный User + JWT
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── tests/
├── habits/                 # Привычки
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── permissions.py
│   ├── tasks.py
│   ├── urls.py
│   └── tests/
├── telegram_bot/           # Интеграция с Telegram
│   ├── services.py
│   └── tests/
├── .env.template
├── .gitignore
├── manage.py
├── pytest.ini
├── requirements.txt
├── ruff.toml
└── README.md
```
## 🔒 Безопасность
- ✅ JWT-аутентификация (djangorestframework-simplejwt)

- ✅ CORS настроен (CORS_ALLOWED_ORIGINS, не *)

- ✅ Секреты — в .env (не в коде)

- ✅ .env и db.sqlite3 в .gitignore

- ✅ Права доступа: пользователь видит/меняет только свои привычки

Перед production-релизом:

``` python
DEBUG = False
ALLOWED_HOSTS = ["your-domain.com"]
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```
## 📄 Лицензия
Проект распространяется под лицензией MIT. См. файл LICENSE.

## 👤 Автор
#### Имя: Геннадий Кокаулин
#### Email: Genchik691@gmail.com
#### GitHub: https://github.com/genchik691
<div align="center">
Сделано с ❤️ в рамках курсовой работы по Django REST Framework

⬆ Наверх

</div> ```

