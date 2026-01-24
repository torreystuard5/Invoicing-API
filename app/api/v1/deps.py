from __future__ import annotations

from fastapi import Depends, Header, HTTPException, status
from sqlmodel import Session, select

from app.core.db import get_session
from app.core.security import hash_api_key
from app.models.api_key import ApiKey


def get_account_id_from_api_key(
    x_api_key: str = Header(alias="X-API-Key"),
    session: Session = Depends(get_session),
) -> int:
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "MISSING_API_KEY", "message": "X-API-Key header required"},
        )

    key_hash = hash_api_key(x_api_key)

    api_key = session.exec(
        select(ApiKey).where(
            ApiKey.key_hash == key_hash,
            ApiKey.revoked_at.is_(None),
        )
    ).first()

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_API_KEY", "message": "Invalid or revoked API key"},
        )

    return api_key.account_id
