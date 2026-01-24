from __future__ import annotations

import hashlib
from typing import Optional

from fastapi import Depends, Header, HTTPException, status
from sqlmodel import Session, select

from app.core.db import get_session
from app.models.api_key import ApiKey


def hash_api_key(plaintext_key: str) -> str:
    """
    Simple SHA-256 hash for API keys.
    The same function should be used when storing and checking keys.
    """
    return hashlib.sha256(plaintext_key.encode("utf-8")).hexdigest()


async def get_account_id_from_api_key(
    session: Session = Depends(get_session),
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
) -> int:
    """
    Dependency that:
    - Reads the X-API-Key header.
    - Hashes it with hash_api_key.
    - Looks it up in the api_keys table.
    - Returns account_id if valid, otherwise 401.
    """
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key",
        )

    key_hash = hash_api_key(x_api_key)

    statement = (
        select(ApiKey)
        .where(ApiKey.key_hash == key_hash)
        .where(ApiKey.revoked_at.is_(None))
    )
    api_key = session.exec(statement).first()

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or revoked API key",
        )

    return api_key.account_id
