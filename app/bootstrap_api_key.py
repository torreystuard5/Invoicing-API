from __future__ import annotations

from sqlmodel import SQLModel

from app.core.db import engine
from app.models.api_key import ApiKey  # noqa: F401  ensure ApiKey is registered


def main() -> None:
    SQLModel.metadata.create_all(engine)


if __name__ == "__main__":
    main()
