# Харків: міський гід

Невеликий, акуратно структурований веб-додаток на FastAPI українською мовою. Проєкт містить головну сторінку, сторінку з інформацією про Харків і форму зворотного зв'язку з POST-запитом та Pydantic-валідацією.

## Структура

```text
city_kharkiv_app/
├── app/
│   ├── main.py
│   ├── core/
│   │   └── config.py
│   ├── routers/
│   │   ├── pages.py
│   │   └── feedback.py
│   ├── schemas/
│   │   └── feedback.py
│   ├── services/
│   │   └── city_service.py
│   ├── templates/
│   └── static/
├── pyproject.toml
└── README.md
```

## Встановлення

Перейдіть у папку проєкту:

```powershell
cd city_kharkiv_app
```

Створіть та активуйте віртуальне середовище:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Встановіть залежності через `pyproject.toml`:

```powershell
pip install -e .
```

## Запуск

```powershell
uvicorn app.main:app --reload
```

Після запуску відкрийте:

- `http://127.0.0.1:8000/` - головна сторінка;
- `http://127.0.0.1:8000/city` - інформація про Харків;
- `http://127.0.0.1:8000/feedback` - форма зворотного зв'язку.

## Особливості

- FastAPI як основа застосунку;
- Jinja2Templates для HTML-шаблонів;
- StaticFiles для CSS та локального зображення;
- Pydantic-схема для перевірки форми;
- чиста структура без `requirements.txt`.
