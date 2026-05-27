from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="IP Geo Service", validation_alias="APP_NAME")
    secret_key: str = Field(default="change-this-secret-key", validation_alias="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=60, validation_alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    mongodb_url: str = Field(default="mongodb://localhost:27017", validation_alias="MONGODB_URL")
    mongodb_db_name: str = Field(default="ip_geo_service", validation_alias="MONGODB_DB_NAME")

    jwt_algorithm: str = "HS256"
    geo_api_base_url: str = "http://ip-api.com/json"
    geo_api_timeout_seconds: float = 8.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
