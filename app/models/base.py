from __future__ import annotations

from datetime import datetime
from typing import Optional, Any, Dict

import sqlalchemy as sa
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON
from sqlmodel import SQLModel, Field, Column


class BaseTable(SQLModel):
    id: Optional[int] = Field(default=None, primary_key=True)

    account_id: int = Field(index=True)

    created_at: datetime | None = Field(
        default=None,
        sa_type=sa.DateTime(timezone=True),
        sa_column_kwargs={"server_default": sa.func.current_timestamp()},
        nullable=False,
    )

    updated_at: datetime | None = Field(
        default=None,
        sa_type=sa.DateTime(timezone=True),
        sa_column_kwargs={
            "onupdate": sa.func.current_timestamp(),
            "server_default": sa.func.current_timestamp(),
        },
        nullable=True,
    )

    # NOTE: use metadata_ as attribute name, mapped to DB column "metadata"
    metadata_: Dict[str, Any] | None = Field(
        default=None,
        sa_column=Column("metadata", SQLiteJSON, nullable=True),
    )
