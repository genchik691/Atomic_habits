# 🧠 Atomic Habits Tracker

> Бэкенд-часть SPA веб-приложения для трекинга полезных привычек, вдохновлённого книгой Джеймса Клира «Атомные привычки».

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2-092E20?style=flat-square&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/DRF-3.15-A30000?style=flat-square)](https://www.django-rest-framework.org/)
[![Celery](https://img.shields.io/badge/Celery-5.4-37814A?style=flat-square&logo=celery&logoColor=white)](https://docs.celeryq.dev/)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=flat-square&logo=redis&logoColor=white)](https://redis.io/)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=flat-square&logo=telegram&logoColor=white)](https://core.telegram.org/bots)
[![Docker](https://img.shields.io/badge/Docker-24+-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)
[![Nginx](https://img.shields.io/badge/Nginx-1.27-009639?style=flat-square&logo=nginx&logoColor=white)](https://nginx.org/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI%2FCD-2088FF?style=flat-square&logo=githubactions&logoColor=white)](https://github.com/features/actions)
[![Tests](https://img.shields.io/badge/tests-19%20passed-brightgreen?style=flat-square)](https://github.com/genchik691/Atomic_habits/actions)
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
- [🐳 Запуск через Docker Compose](#-запуск-через-docker-compose)
- [⚙️ CI/CD (GitHub Actions)](#-cicd-github-actions)
- [🚀 Деплой на сервер](#-деплой-на-сервер)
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
- 🐳 Docker Compose для запуска всего стека одной командой
- ⚙️ CI/CD через GitHub Actions (тесты → линт → сборка → деплой)
- 🚀 Автоматический деплой на сервер Яндекс Cloud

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
| **БД (Docker/prod)** | PostgreSQL 16 |
| **Веб-сервер** | Gunicorn + Nginx |
| **Контейнеризация** | Docker, Docker Compose |
| **CI/CD** | GitHub Actions, GHCR (GitHub Container Registry) |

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
| `GET` | `/api/habits/public/` | Публичные привычки (только чтение, доступно без авторизации) |

---

## 🏗 Архитектура
┌──────────────┐ HTTP ┌──────────────┐ ORM ┌──────────────┐
│ Frontend │ ──────────────▶ │ Nginx │ ─────────────▶ │ PostgreSQL │
│ (SPA) │ ◀────────────── │ (proxy) │ ◀───────────── │ │
└──────────────┘ JSON, JWT └──────┬───────┘ └──────────────┘
│
│ proxy_pass
▼
┌──────────────┐
│ Django + DRF │
│ (Gunicorn) │
└──────┬───────┘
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
git clone https://github.com/genchik691/Atomic_habits.git
cd Atomic_habits
```
### 2. Виртуальное окружение
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```
### 3. Настройка .env
```bash
cp .env.template .env
Заполните значения (см. Переменные окружения).
```
### 4. Миграции и суперпользователь
```bash
python manage.py migrate
python manage.py createsuperuser
```
### 5. Запуск Redis
```bash
# Windows (скачайте с https://github.com/tporadowski/redis/releases):
redis-server.exe

# Linux/macOS:
redis-server

# или через Docker:
docker run -d -p 6379:6379 redis:7
Проверка: redis-cli ping → PONG
```
### 6. Django
```bash
python manage.py runserver
```
### 7. Celery (два отдельных терминала)
```bash
# Worker — Windows обязательно --pool=solo
celery -A config worker -l info --pool=solo

# Beat — расписание
celery -A config beat -l info
```
### 8. Открыть в браузере
- 🔧 Админка: http://127.0.0.1:8000/admin/

- 📘 Swagger: http://127.0.0.1:8000/api/docs/

- 📕 Redoc: http://127.0.0.1:8000/api/redoc/

## 🔐 Переменные окружения

### 📋 Сводная таблица

| Переменная | Пример значения | Где взять / назначение |
|:---|:---|:---|
| `SECRET_KEY` | `django-insecure-...` | Сгенерировать: `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DEBUG` | `True` / `False` | Для разработки — `True`, для сервера — `False` |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost,web,nginx` | Разрешённые хосты через запятую |
| `POSTGRES_DB` | `atomic_habits` | Имя базы данных (для Docker) |
| `POSTGRES_USER` | `postgres` | Пользователь БД (для Docker) |
| `POSTGRES_PASSWORD` | `postgres` | Пароль БД (для Docker) |
| `REDIS_URL` | `redis://localhost:6379/0` | Локальный Redis; в Docker — `redis://redis:6379/0` |
| `TELEGRAM_BOT_TOKEN` | `123456:AAH...` | Токен бота из [@BotFather](https://t.me/BotFather) |
| `EMAIL_BACKEND` | `django.core.mail.backends.console.EmailBackend` | Для разработки — письма в консоль |
| `DEFAULT_FROM_EMAIL` | `noreply@atomic-habits.local` | Адрес отправителя писем |

> ⚠️ Никогда не коммитьте `.env` — он должен быть в `.gitignore`.

## 📚 API и документация

После запуска сервера доступны:

| Интерфейс | URL |
|:---|:---|
| Swagger UI | http://127.0.0.1:8000/api/docs/ |
| Redoc | http://127.0.0.1:8000/api/redoc/ |
| OpenAPI schema (JSON) | http://127.0.0.1:8000/api/schema/ |

**Аутентификация**: JWT в заголовке `Authorization: Bearer <access_token>`.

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
### Создание бота

1. Найдите @BotFather в Telegram

2. Отправьте /newbot, задайте имя и юзернейм (заканчивается на _bot)

3. Скопируйте токен в TELEGRAM_BOT_TOKEN в .env

### Привязка chat_id

1. Узнайте свой chat_id через @userinfobot

2. Отправьте POST на /api/users/telegram/link/:

```json
{"telegram_chat_id": "123456789"}
```
### Расписание
Задача habits.tasks.send_habit_reminders запускается каждую минуту (настраивается в CELERY_BEAT_SCHEDULE). Она проверяет привычки, чьё время совпадает с текущим (±1 минута), и отправляет напоминание в Telegram.

🧪 Тесты
```bash
# Все тесты
pytest -v

# С покрытием
pytest --cov=. --cov-report=term-missing

# HTML-отчёт (htmlcov/index.html)
pytest --cov=. --cov-report=html
```
#### Текущее состояние: ✅ 19 тестов, покрытие ≥ 80%.

### Покрытые сценарии:

✅ Валидаторы модели (7 тестов)

✅ CRUD привычек через API

✅ Пагинация (limit/offset/count/results)

✅ Права доступа (чужие привычки → 404)

✅ Публичные привычки

✅ JWT-аутентификация

✅ Сервис Telegram (успех / ошибка / нет токена)

## 🐳 Сервисы Docker Compose

| 🧩 Сервис | 📦 Образ / сборка | 🔌 Порт | 💾 Том | 🎯 Назначение |
|:---|:---|:---:|:---|:---|
| `db` | `postgres:16-alpine` | `expose 5432` | `postgres_data` | 🗄️ База данных |
| `redis` | `redis:7-alpine` | `expose 6379` | `redis_data` | ⚡ Брокер Celery |
| `web` | `build: .` | `expose 8000` | `.:/app` | 🐍 Django + Gunicorn |
| `celery_worker` | `build: .` | — | `.:/app` | ⚙️ Выполнение задач |
| `celery_beat` | `build: .` | — | `.:/app` | ⏰ Расписание задач |
| `nginx` | `nginx:1.27-alpine` | `80:80` | `./nginx.conf`, `static_volume`, `media_volume` | 🌐 Обратный прокси |

> ℹ️ `db` и `redis` используют `expose`, а не `ports` — внешнее подключение к ним не планируется.
> 📦 Данные сохраняются в именованных томах `postgres_data` и `redis_data`.

### Запуск
```bash
docker compose up --build -d
```
> ℹ️ Первый запуск: сервис web автоматически выполняет python manage.py migrate и collectstatic перед стартом Gunicorn (см. command в docker-compose.yml). Отдельно запускать миграции не нужно.

### Проверка
```bash
docker compose ps
```
- Все сервисы должны быть Up (или healthy).

### Откройте в браузере:

- API Root: http://localhost/api/

- Swagger: http://localhost/api/docs/

- Публичные привычки: http://localhost/api/habits/public/

### Остановка и логи
```bash
docker compose down          # остановить контейнеры
docker compose down -v       # остановить + удалить тома (данные БД и Redis)

docker compose logs -f web
docker compose logs -f celery_worker
docker compose logs -f celery_beat
```
## ⚙️ CI/CD (GitHub Actions)

Файл `.github/workflows/deploy.yml` автоматически запускается при `push` в `develop` и `main`, а также при `pull_request` в эти ветки.

### 🧩 Что делает workflow

| 🛠 Job | 📋 Что делает | ▶️ Когда запускается |
|:---|:---|:---|
| `test` | Запускает `pytest` с PostgreSQL | Всегда |
| `lint` | Запускает `ruff check .` | После `test` |
| `build-and-push` | Собирает Docker-образ и пушит в GHCR | После `lint`, только `push` в `develop`/`main` |
| `deploy` | Подключается по SSH, `docker compose pull && up -d` | После `build-and-push`, только `push` в `develop`/`main` |

### 🔑 Secrets, которые нужно добавить в GitHub

**Settings → Secrets and variables → Actions**:

| 🔐 Secret | 📌 Значение |
|:---|:---|
| `DEPLOY_HOST` | IP сервера (например, `84.201.180.235`) |
| `DEPLOY_USER` | Пользователь SSH (например, `gench-admin`) |
| `DEPLOY_SSH_KEY` | Приватный SSH-ключ (весь текст `id_ed25519`) |
| `SECRET_KEY` | Django `SECRET_KEY` |

### ⚙️ Как это работает

1. `push` в `develop` → запускается `test` → `lint` → `build-and-push` → `deploy`.
2. Если тесты упали — `lint` и `deploy` **не выполняются** (pipeline останавливается).
3. `build-and-push` собирает образ и пушит в `ghcr.io/genchik691/atomic_habits:latest`.
4. `deploy` подключается к серверу, делает `docker compose pull && up -d`.

## 🚀 Деплой на сервер
Сервер: 84.201.180.235 (Яндекс Cloud, ВМ gench-hdd-691).

### Что настроено на сервере

- Docker + Docker Compose
- SSH-доступ для `gench-admin`
- Папка `/home/gench-admin/Atomic_habits` с файлами:
  - `docker-compose.prod.yml`
  - `nginx.conf`
  - `.env`


### 🌐 Доступные URL

| 🖥️ Интерфейс | 🔗 URL |
|:---|:---|
| 🏠 API Root | http://84.201.180.235/api/ |
| 📘 Swagger UI | http://84.201.180.235/api/docs/ |
| 🌍 Публичные привычки | http://84.201.180.235/api/habits/public/ |
| 🔧 Админка | http://84.201.180.235/admin/ |

## Ручной перезапуск на сервере
```bash
cd /home/gench-admin/Atomic_habits
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml up -d
docker compose -f docker-compose.prod.yml ps
```

## 📁 Структура проекта
```json
Atomic_habits/
├── config/                     # Django-проект (settings, urls, celery)
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
├── users/                      # Кастомный User + JWT
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── tests/
├── habits/                     # Привычки
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── permissions.py
│   ├── tasks.py
│   ├── urls.py
│   └── tests/
├── telegram_bot/               # Интеграция с Telegram
│   ├── services.py
│   └── tests/
├── .github/
│   └── workflows/
│       └── deploy.yml          # CI/CD
├── docker-compose.yml          # Локальный стек
├── docker-compose.prod.yml     # Стек на сервере
├── Dockerfile                  # Сборка образа
├── .dockerignore               # Исключения для Docker
├── nginx.conf                  # Конфигурация Nginx
├── .env.template
├── .gitignore
├── manage.py
├── pytest.ini
├── requirements.txt
├── ruff.toml
└── README.md
```
## 🔒 Безопасность
✅ JWT-аутентификация (djangorestframework-simplejwt)

✅ CORS настроен (CORS_ALLOWED_ORIGINS, не *)

✅ Секреты — в .env (не в коде)

✅ .env и db.sqlite3 в .gitignore

✅ Права доступа: пользователь видит/меняет только свои привычки

Перед production-релизом:

```python
DEBUG = False
ALLOWED_HOSTS = ["84.201.180.235"]
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```
## 📄 Лицензия

Проект распространяется под лицензией **MIT**. См. файл [LICENSE](LICENSE).

## 👤 Автор
### Имя: Геннадий Кокаулин
### Email: Genchik691@gmail.com
### GitHub: https://github.com/genchik691
<div align="center">
Сделано с ❤️ в рамках курсовой работы по Django REST Framework/Docker:ИТОГОВОЕ ЗАДАНИЕ!

⬆ Наверх

</div> ``