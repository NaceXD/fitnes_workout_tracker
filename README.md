![CI](https://github.com/NaceXD/fitnes_workout_tracker/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.165-009688?logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-336791?logo=postgresql)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

# Fitness Workout Tracker

REST API для отслеживания тренировок и прогресса, построенный на **FastAPI** с использованием **Clean Architecture**.

---

## 🚀 Быстрый старт

### Требования

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (или Docker + Docker Compose)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) — быстрый менеджер пакетов Python
- Python 3.14 (uv установит его автоматически)

### Установка

```bash
# 1. Клонировать репозиторий
git clone https://github.com/NaceXD/fitness_workout_tracker.git
cd fitness_workout_tracker

# 2. Создать .env из примера
cp .env.example .env
# Отредактируйте .env при необходимости (дефолты работают для локалки)

# 3. Установить зависимости
uv sync

# 4. Поднять PostgreSQL + Redis
docker compose up -d

# 5. Применить миграции
uv run alembic upgrade head

# 6. Наполнить справочник упражнений
uv run python -m scripts.seed_exercises

# 7. Запустить приложение
uv run uvicorn src.app.main:app --reload
```

Откройте **<http://127.0.0.1:8000/docs>** — Swagger UI готов к использованию.

### Первые шаги

1. `POST /auth/register` — создать аккаунт
2. Нажать **Authorize** → войти через `username` (email) + `password`
3. `GET /users/me` — убедиться, что аутентификация работает
4. `GET /exercises/` — посмотреть список упражнений
5. `POST /workouts/` — создать первую тренировку

---

## ✨ Возможности

- 🔐 **JWT-аутентификация** — регистрация, логин, защищённые эндпоинты, хэширование паролей Argon2
- 🛡 **Безопасность** — валидация сложности пароля, rate limiting по IP и email (429 с заголовком `Retry-After`), brute-force защита (10 неудач → блокировка на 15 минут, 423), защита от гонки при регистрации
- 🏋️ **Тренировки** — полный CRUD с упражнениями, подходами, повторениями, весом и явным порядком (`position`)
- 🧩 **Упражнения** — справочник с поиском без учёта регистра, `get-or-create` семантика и функциональный уникальный индекс
- 📊 **Отчёты** — сводка за период, личные рекорды, прогресс по упражнению, топ упражнений по объёму
- ⚡ **Кеширование** — справочник упражнений кешируется в Redis с автоматической инвалидацией при создании
- 📝 **Структурированное логирование** — `structlog` с `request_id`, `client_ip` в contextvars, dev/prod рендереры, security и audit события
- 🐳 **Готово к Docker** — PostgreSQL + Redis через Docker Compose
- 🧪 **119 тестов** — unit (быстрые, без БД) и integration (API + БД)

---

## 🛠 Стек технологий

| Категория      | Технологии                                              |
|----------------|---------------------------------------------------------|
| Язык           | Python 3.14                                             |
| Web            | FastAPI, Uvicorn, Pydantic v2                           |
| База данных    | PostgreSQL 18, SQLAlchemy 2.0 (async), Alembic          |
| Кеш            | Redis 7, redis-py (asyncio)                             |
| Аутентификация | PyJWT, pwdlib[argon2]                                   |
| Инфраструктура | Docker Compose, `uv` (менеджер пакетов)                 |
| Логирование    | structlog                                               |
| Тестирование   | pytest, pytest-asyncio, httpx, fakeredis                |
| Качество кода  | Ruff                                                    |

---

## 🏗 Архитектура

Проект следует принципам **Clean Architecture** (гексагональная / порты и адаптеры):

```
┌──────────────────────────────────────────────────┐
│                   API Layer                      │
│    FastAPI роутеры · Pydantic схемы · DI         │
└───────────────────────┬──────────────────────────┘
                        │ Depends()
┌───────────────────────▼──────────────────────────┐
│              Application Layer                   │
│            Сервисы · бизнес-логика               │
└───────────────────────┬──────────────────────────┘
                        │ Protocols (Ports)
┌───────────────────────▼──────────────────────────┐
│                Domain Layer                      │
│        Сущности (dataclasses) · Протоколы        │
└───────────────────────▲──────────────────────────┘
                        │ implements
┌───────────────────────┴──────────────────────────┐
│              Infrastructure Layer                │
│   PostgreSQL · Redis · JWT · Argon2 · Cache      │
└──────────────────────────────────────────────────┘
```

**Ключевые принципы:**

- **Domain** ни от чего не зависит.
- **Application** зависит только от портов Domain.
- **Infrastructure** реализует порты — можно заменить Postgres на что угодно, не трогая бизнес-логику.
- **API** тонкий — валидирует вход, вызывает сервисы, сериализует ответ.
- **DI** через FastAPI `Depends` — никаких глобальных зависимостей, легко тестировать с фейками.

---

## 📁 Структура проекта

```
src/app/
├── api/
│   ├── middleware.py           # Логирование запросов + request_id
│   ├── security.py             # get_current_user (JWT)
│   ├── deps.py                 # Фабрики DI
│   ├── router.py               # Главный роутер API
│   ├── routers/                # Группы эндпоинтов
│   └── schemas/                # Pydantic модели запросов/ответов
├── application/
│   ├── services/               # Бизнес-логика
│   └── utils.py                # email_hash helper
├── domain/
│   ├── entities/               # Dataclasses (User, Workout, ...)
│   └── ports/                  # Протоколы (Repository, Cache, ...)
├── infrastructure/
│   ├── adapters/               # Postgres, Redis, JWT, Argon2
│   ├── models/                 # SQLAlchemy ORM модели
│   ├── protocols.py            # RedisLike протокол
│   └── redis.py                # Redis клиенты (основной + health)
├── config.py                   # Pydantic Settings
├── database/                   # Engine, session, Base
├── exceptions.py               # Иерархия AppError
├── logging_config.py           # Настройка structlog
└── main.py                     # FastAPI приложение

alembic/                        # Миграции
scripts/seed_exercises.py       # Seeder упражнений
tests/
├── api/                        # HTTP-тесты (реальная БД)
├── unit/                       # Unit-тесты (фейки)
├── conftest.py
└── fakes.py
```

---

## ⚙️ Переменные окружения

Скопируйте `.env.example` в `.env` и при необходимости отредактируйте.

| Переменная                  | Описание                                   | По умолчанию |
|-----------------------------|--------------------------------------------|--------------|
| `DB_HOST`                   | Хост PostgreSQL                            | `localhost`  |
| `DB_PORT`                   | Порт PostgreSQL                            | `5432`       |
| `DB_USER`                   | Пользователь PostgreSQL                    | —            |
| `DB_PASSWORD`               | Пароль PostgreSQL                          | —            |
| `DB_NAME`                   | Имя базы данных                            | —            |
| `JWT_SECRET`                | Секрет для подписи JWT                     | —            |
| `JWT_ALGORITHM`             | Алгоритм JWT                               | `HS256`      |
| `JWT_EXPIRE_MINUTES`        | Время жизни access-токена (минуты)         | `60`         |
| `REDIS_HOST`                | Хост Redis                                 | `localhost`  |
| `REDIS_PORT`                | Порт Redis                                 | `6379`       |
| `REDIS_DB`                  | Номер базы Redis                           | `0`          |
| `LOGIN_IP_LIMIT`            | Максимум попыток логина с одного IP        | `20`         |
| `LOGIN_EMAIL_LIMIT`         | Максимум попыток логина на один email      | `10`         |
| `LOGIN_WINDOW_SECONDS`      | Окно rate limit (секунды)                  | `60`         |
| `BRUTE_FORCE_MAX_FAILURES`  | Неудач до блокировки аккаунта              | `10`         |
| `BRUTE_FORCE_BLOCK_SECONDS` | Длительность блокировки (секунды)          | `900`        |
| `ENVIRONMENT`               | `dev` (консольные логи) или `prod` (JSON)  | `dev`        |

`JWT_SECRET` для локалки можно сгенерировать так:

```bash
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 📚 Документация API

| Группа      | Эндпоинты                                                                                    |
|-------------|----------------------------------------------------------------------------------------------|
| Auth        | `POST /auth/register` · `POST /auth/login`                                                   |
| Users       | `GET /users/me`                                                                              |
| Exercises   | `POST /exercises/` · `GET /exercises/` · `GET /exercises/{id}`                               |
| Workouts    | `POST /workouts/` · `GET /workouts/` · `GET /workouts/{id}` · `PUT /workouts/{id}` · `DELETE /workouts/{id}` |
| Reports     | `GET /reports/summary` · `GET /reports/records` · `GET /reports/progress/{exercise_id}` · `GET /reports/top-exercises` |
| Health      | `GET /health` · `GET /health/redis`                                                          |

Интерактивная документация:

- **Swagger UI** — <http://127.0.0.1:8000/docs>
- **ReDoc** — <http://127.0.0.1:8000/redoc>

### Скриншоты Swagger UI

![Swagger UI — Auth, Users, Workouts, Exercises](docs/swagger.png)
![Swagger UI — Reports и Health](docs/swagger-reports.png)

---

## 🧪 Тестирование

```bash
# Все тесты
uv run pytest -v

# Только unit-тесты (быстро, без БД)
uv run pytest tests/unit/ -v

# Только API-тесты (с тестовой БД, создаётся автоматически)
uv run pytest tests/api/ -v
```

**Структура:**

- `tests/unit/` — бизнес-логика с фейками. Без Postgres, без Redis. Выполняются за миллисекунды.
- `tests/api/` — полноценные HTTP-тесты против тестовой БД (`fitness_test`, создаётся и удаляется автоматически).

API-тесты используют:

- `httpx.AsyncClient` с `ASGITransport` — без реального сервера
- `fakeredis` — in-memory Redis
- Реальный PostgreSQL в базе `fitness_test`

---

## 🔧 Разработка

### Линтер и форматтер

```bash
uv run ruff check . --fix
uv run ruff format .
```

### Миграции

```bash
# Создать миграцию после изменения моделей
uv run alembic revision --autogenerate -m "описание изменений"

# Применить миграции
uv run alembic upgrade head

# Откатить последнюю миграцию
uv run alembic downgrade -1
```

### Seeder упражнений

```bash
uv run python -m scripts.seed_exercises
```

Идемпотентный — можно запускать повторно. Существующие упражнения пропускаются.

### Логи

- **Dev** (`ENVIRONMENT=dev`) — цветной вывод в консоль через `ConsoleRenderer`
- **Prod** (`ENVIRONMENT=prod`) — JSON-строки через `JSONRenderer`, готово для ELK / Loki

Каждый запрос несёт `request_id` и `client_ip` в `contextvars` — они автоматически появляются во всех логах этого запроса (сервисы, адаптеры, middleware).

Пример (dev):

```
2026-12-23T11:20:13Z [info    ] http.request [app.api.middleware] client_ip=127.0.0.1 duration_ms=2.5 method=GET path=/health status_code=200 request_id=...
```

---

## 🔒 Безопасность

- **Пароли** — Argon2id (через `pwdlib`), валидация сложности и белый список спецсимволов
- **JWT** — подписанные, с `sub` и `exp`; проверяются на каждом защищённом эндпоинте
- **Rate limiting** — по IP и email, с заголовком `Retry-After` при 429
- **Brute-force** — после `N` неудач аккаунт блокируется на `M` секунд (423 Locked), счётчик сбрасывается при успешном логине
- **Защита от гонки при регистрации** — `IntegrityError` на unique-constraint превращается в аккуратный `409 Conflict`
- **Защита ПДн** — email хэшируется (`sha256[:8]`) перед попаданием в логи
- **Секреты не логируются** — пароли, токены и raw email не попадают в лог

---

## 📝 Лицензия

MIT © 2026 NaceXD

---
