from pathlib import Path


class Settings:
    """Central application settings."""

    project_name: str = "Каталог фільмів"
    project_description: str = "Сучасний CRUD-додаток для керування колекцією фільмів"

    base_dir: Path = Path(__file__).resolve().parents[2]
    database_url: str = f"sqlite:///{base_dir / 'movies.sqlite3'}"
    templates_dir: Path = base_dir / "app" / "templates"
    static_dir: Path = base_dir / "app" / "static"


settings = Settings()
