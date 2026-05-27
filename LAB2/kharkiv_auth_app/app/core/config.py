from pathlib import Path

from pydantic import BaseModel


class Settings(BaseModel):
    project_name: str = "Kharkiv Auth App"
    session_secret_key: str = "kharkiv-auth-lab-secret-key"
    database_name: str = "kharkiv_auth.sqlite3"

    @property
    def base_dir(self) -> Path:
        return Path(__file__).resolve().parents[2]

    @property
    def app_dir(self) -> Path:
        return self.base_dir / "app"

    @property
    def templates_dir(self) -> Path:
        return self.app_dir / "templates"

    @property
    def static_dir(self) -> Path:
        return self.app_dir / "static"

    @property
    def database_path(self) -> Path:
        return self.base_dir / self.database_name


settings = Settings()
