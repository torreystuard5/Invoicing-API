from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    project_name: str = "Invoicing API"
    api_v1_prefix: str = "/v1"

    # SQLite for dev; Postgres can be added later
    database_url: str = Field(
        default="sqlite:///./dev.db",
        description="SQLite for dev; Postgres can be added later",
    )

    class Config:
        env_file = ".env"


settings = Settings()
