from __future__ import annotations

from pydantic_settings import BaseSettings
from pydantic import AnyUrl


class Settings(BaseSettings):
    # Environment
    app_env: str = "development"

    # Database
    database_url: AnyUrl = "sqlite:///dev.db"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
