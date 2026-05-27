# Movie CRUD App

Веб-додаток українською мовою на FastAPI для керування каталогом фільмів. Проєкт реалізує повний CRUD для сутності `Movie` та використовує SQLite, SQLAlchemy, Jinja2Templates і чистий CSS без Bootstrap/Tailwind.

## Функціональність

- створення нового фільму;
- перегляд списку фільмів;
- перегляд детальної сторінки одного фільму;
- редагування фільму;
- видалення фільму через POST-запит;
- серверна валідація форми з повідомленнями українською мовою;
- автоматичне створення SQLite-бази та стартових записів.

## Структура проєкту

```text
movie_crud_app/
├── app/
│   ├── main.py
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   ├── database.py
│   │   └── init_db.py
│   ├── models/
│   │   └── movie.py
│   ├── repositories/
│   │   └── movie_repository.py
│   ├── routers/
│   │   └── movies.py
│   ├── schemas/
│   │   └── movie.py
│   ├── services/
│   │   └── movie_service.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   └── movies/
│   │       ├── list.html
│   │       ├── detail.html
│   │       ├── create.html
│   │       └── edit.html
│   └── static/
│       └── css/
│           └── styles.css
├── pyproject.toml
└── README.md
```

## Запуск

Перейдіть у папку проєкту:

```powershell
cd movie_crud_app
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

Запустіть сервер:

```powershell
uvicorn app.main:app --reload
```

Після запуску відкрийте у браузері:

```text
http://127.0.0.1:8000
```

## Маршрути

- `GET /` — головна сторінка;
- `GET /movies` — список фільмів;
- `GET /movies/{movie_id}` — перегляд одного фільму;
- `GET /movies/create` — форма створення фільму;
- `POST /movies/create` — створення фільму;
- `GET /movies/{movie_id}/edit` — форма редагування фільму;
- `POST /movies/{movie_id}/edit` — оновлення фільму;
- `POST /movies/{movie_id}/delete` — видалення фільму.

## База даних

SQLite-файл `movies.sqlite3` створюється автоматично під час першого запуску. Якщо таблиця `movies` порожня, додаток додає кілька стартових фільмів, щоб каталог одразу мав дані для перегляду.
