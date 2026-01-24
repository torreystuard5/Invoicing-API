from __future__ import annotations

import os
from typing import Optional
from urllib.parse import urlparse


class Settings:
    def __init__(self) -> None:
        # Environment
        self.app_env: str = os.getenv("APP_ENV", "development")

        # Database
        # Render will set DATABASE_URL if you later add a managed DB.
        default_db = "sqlite:///dev.db"
        self.database_url: str = os.getenv("DATABASE_URL", default_db)


settings = Settings()
