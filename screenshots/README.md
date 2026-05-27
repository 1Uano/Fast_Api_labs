# Скриншоты лабораторных работ

Скриншоты сгенерированы скриптом `scripts/screenshot_labs.py`.
Все приложения запускались локально через FastAPI/Uvicorn; для снятия изображений использовался Playwright Chromium.

Повторный запуск:

```powershell
python scripts\screenshot_labs.py
```

Если Playwright отсутствует в окружении:

```powershell
python -m pip install playwright
python -m playwright install chromium
```

## Найденные лабораторные работы

### LAB1: LAB1 / city_kharkiv_app

- Путь: `LAB1/city_kharkiv_app`
- Framework: FastAPI, Jinja2Templates, StaticFiles
- Зависимости: fastapi, uvicorn[standard], jinja2, python-multipart, email-validator
- Frontend/API: HTML/Jinja frontend + FastAPI backend; отдельной frontend-сборки нет
- Запуск по README: `uvicorn app.main:app --reload` (порт по умолчанию Uvicorn: 8000)
- Запуск для скриншотов: `http://127.0.0.1:8101`
- Папка скриншотов: `screenshots/lab1/`

Снятые страницы:
- `screenshots/lab1/home.png`
- `screenshots/lab1/city.png`
- `screenshots/lab1/feedback_form.png`
- `screenshots/lab1/api_docs.png`
- `screenshots/lab1/redoc.png`
- `screenshots/lab1/feedback_success.png`

Проблемы при открытии страниц: не обнаружены.

### LAB2: LAB2 / kharkiv_auth_app

- Путь: `LAB2/kharkiv_auth_app`
- Framework: FastAPI, Jinja2Templates, SessionMiddleware, SQLite
- Зависимости: fastapi, uvicorn[standard], jinja2, python-multipart, pydantic, itsdangerous
- Frontend/API: HTML/Jinja frontend с формами авторизации; SQLite backend
- Запуск по README: `uvicorn app.main:app --reload` (порт по умолчанию Uvicorn: 8000)
- Запуск для скриншотов: `http://127.0.0.1:8102`
- Папка скриншотов: `screenshots/lab2/`

Снятые страницы:
- `screenshots/lab2/home.png`
- `screenshots/lab2/city.png`
- `screenshots/lab2/login.png`
- `screenshots/lab2/register.png`
- `screenshots/lab2/api_docs.png`
- `screenshots/lab2/redoc.png`
- `screenshots/lab2/login_registered.png`
- `screenshots/lab2/profile.png`
- `screenshots/lab2/admin.png`

Примечания:
- Через форму регистрации создан тестовый пользователь `screenuser20260508112105`.
- Тестовые пользователи с префиксом `screenuser` очищаются после снятия скриншотов.

Проблемы при открытии страниц: не обнаружены.

### LAB3: LAB3 / movie_crud_app

- Путь: `LAB3/movie_crud_app`
- Framework: FastAPI, Jinja2Templates, SQLAlchemy, SQLite
- Зависимости: fastapi, uvicorn[standard], sqlalchemy, jinja2, pydantic, python-multipart
- Frontend/API: HTML/Jinja CRUD frontend; SQLite backend
- Запуск по README: `uvicorn app.main:app --reload` (порт по умолчанию Uvicorn: 8000)
- Запуск для скриншотов: `http://127.0.0.1:8103`
- Папка скриншотов: `screenshots/lab3/`

Снятые страницы:
- `screenshots/lab3/home.png`
- `screenshots/lab3/movies_list.png`
- `screenshots/lab3/create_movie.png`
- `screenshots/lab3/api_docs.png`
- `screenshots/lab3/redoc.png`
- `screenshots/lab3/movie_detail.png`
- `screenshots/lab3/edit_movie.png`

Примечания:
- Через форму создания добавлен тестовый фильм `Screenshot Movie 20260508112119`.
- Тестовые фильмы с названием `Screenshot Movie ...` очищаются после снятия скриншотов.

Проблемы при открытии страниц: не обнаружены.

### LAB4: LAB4 / ip_geo_service

- Путь: `LAB4/ip_geo_service`
- Framework: FastAPI, Jinja2Templates, JWT auth, MongoDB repository layer
- Зависимости: fastapi, uvicorn[standard], jinja2, python-multipart, pydantic, pydantic-settings, email-validator, motor, httpx, PyJWT, bcrypt
- Frontend/API: HTML/Jinja frontend + защищенный REST API; в обычном запуске нужен MongoDB
- Запуск по README: `uvicorn app.main:app --reload` (порт по умолчанию Uvicorn: 8000)
- Запуск для скриншотов: `http://127.0.0.1:8104`
- Папка скриншотов: `screenshots/lab4/`

Снятые страницы:
- `screenshots/lab4/home.png`
- `screenshots/lab4/login.png`
- `screenshots/lab4/register.png`
- `screenshots/lab4/api_docs.png`
- `screenshots/lab4/redoc.png`
- `screenshots/lab4/dashboard_empty.png`
- `screenshots/lab4/dashboard_result.png`
- `screenshots/lab4/history.png`

Примечания:
- Локальный MongoDB недоступен, поэтому для скриншотов LAB4 использовала встроенную в скрипт in-memory тестовую базу и стабильный geo-ответ.
- Через web UI создан тестовый пользователь `geo20260508112131` и выполнен lookup `8.8.8.8`.

Проблемы при открытии страниц: не обнаружены.

## Итого

- Обработано лабораторных работ: 4
- Всего создано скриншотов: 30
- Ошибок открытия/снятия: 0
