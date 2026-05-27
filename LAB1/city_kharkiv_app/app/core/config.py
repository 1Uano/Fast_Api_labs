from pathlib import Path


class Settings:
    app_name: str = "Харків: міський гід"
    app_version: str = "0.1.0"
    static_url: str = "/static"

    base_dir: Path = Path(__file__).resolve().parents[1]
    templates_dir: Path = base_dir / "templates"
    static_dir: Path = base_dir / "static"


settings = Settings()
