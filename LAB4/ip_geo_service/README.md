# Лабораторна робота №4: сервіс геолокації IP

Тема: розробка REST API сервісу на основі FastAPI з використанням сучасних механізмів обробки HTTP-запитів, валідації даних та авторизації користувачів.

Проєкт приймає IP-адресу, перевіряє її коректність, отримує геолокаційні дані через зовнішній API, зберігає історію запитів у MongoDB та дозволяє переглядати історію тільки авторизованому користувачу.

## Функціональність

- Реєстрація користувачів з хешуванням пароля.
- Вхід користувача та отримання JWT access token.
- Захищений маршрут `/api/auth/me`.
- Захищений пошук геолокації IP через `/api/geo/lookup`.
- Перевірка IP через стандартний модуль Python `ipaddress`.
- Збереження кожного IP-запиту в MongoDB у колекції `geo_requests`.
- Перегляд тільки власної історії запитів через `/api/history`.
- Україномовні HTTP-помилки.
- Невеликий адаптивний веб-інтерфейс без Bootstrap і Tailwind.
- Тести повного користувацького маршруту без реального MongoDB та без реального інтернету.

## Структура проєкту

```text
ip_geo_service/
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── exceptions.py
│   ├── db/
│   │   └── mongodb.py
│   ├── dependencies/
│   │   └── auth.py
│   ├── models/
│   │   ├── user.py
│   │   └── geo_request.py
│   ├── repositories/
│   │   ├── user_repository.py
│   │   └── geo_request_repository.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── geo.py
│   │   ├── history.py
│   │   └── pages.py
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── user.py
│   │   └── geo.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── geo_service.py
│   │   └── ip_validation_service.py
│   ├── templates/
│   └── static/
├── tests/
├── pyproject.toml
├── .env.example
└── README.md
```

## Підготовка середовища

Перейдіть у теку проєкту:

```powershell
cd ip_geo_service
```

Створіть та активуйте віртуальне середовище:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Встановіть залежності з `pyproject.toml`:

```powershell
pip install -e .
```

Файл `requirements.txt` не використовується і не потрібен.

## Налаштування `.env`

Створіть `.env` на основі прикладу:

```powershell
copy .env.example .env
```

Приклад змінних:

```env
APP_NAME=IP Geo Service
SECRET_KEY=change-this-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=60
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=ip_geo_service
```

Для реального запуску змініть `SECRET_KEY` на довге випадкове значення.

## Запуск MongoDB

Якщо встановлений Docker, найпростіший варіант:

```powershell
docker run --name ip-geo-mongo -p 27017:27017 -d mongo:7
```

Якщо MongoDB встановлена локально, достатньо запустити сервіс MongoDB так, щоб він був доступний за адресою:

```text
mongodb://localhost:27017
```

## Запуск сервера

```powershell
uvicorn app.main:app --reload
```

Після запуску доступні адреси:

- Веб-інтерфейс: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Основні API endpoints

### `POST /api/auth/register`

Реєструє користувача.

```json
{
  "username": "ivan",
  "email": "ivan@example.com",
  "password": "strong-password"
}
```

Якщо `username` або `email` вже існує, повертається HTTP 409.

### `POST /api/auth/login`

Повертає JWT access token.

```json
{
  "username_or_email": "ivan",
  "password": "strong-password"
}
```

Якщо логін або пароль неправильні, повертається HTTP 401.

### `GET /api/auth/me`

Повертає дані поточного користувача. Потрібен заголовок:

```text
Authorization: Bearer <access_token>
```

### `POST /api/geo/lookup`

Перевіряє IP-адресу, отримує геолокацію та зберігає запит в історію.

```json
{
  "ip_address": "8.8.8.8"
}
```

Можливі помилки:

- HTTP 400: некоректна IP-адреса.
- HTTP 401: користувач не авторизований.
- HTTP 404: геолокаційні дані не знайдено.
- HTTP 502: помилка зовнішнього API.
- HTTP 500: помилка бази даних.

### `GET /api/history`

Повертає історію IP-запитів поточного користувача. Історія інших користувачів не показується.

## Перевірка через браузер

1. Відкрийте `http://127.0.0.1:8000`.
2. Натисніть `Реєстрація` та створіть користувача.
3. Після реєстрації відкриється панель перевірки IP.
4. Введіть IP-адресу, наприклад `8.8.8.8`.
5. Перейдіть на сторінку `Історія`, щоб побачити збережений запит.

## Перевірка через Swagger UI

1. Відкрийте `http://127.0.0.1:8000/docs`.
2. Виконайте `POST /api/auth/register`.
3. Виконайте `POST /api/auth/login` та скопіюйте `access_token`.
4. Натисніть `Authorize` і вставте token як Bearer-токен.
5. Виконайте `POST /api/geo/lookup`.
6. Виконайте `GET /api/history`.

## Запуск тестів

```powershell
pytest
```

Тести використовують in-memory MongoDB-заміну та мок зовнішнього geo API, тому не потребують реального інтернету й не змінюють основну базу даних.
