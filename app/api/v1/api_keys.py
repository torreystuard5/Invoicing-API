from __future__ import annotations

from datetime import datetime
from typing import List, Optional

import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import Session, select

from app.core.db import get_session
from app.core.security import hash_api_key, get_account_id_from_api_key
from app.models.api_key import ApiKey

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


class ApiKeyCreate(BaseModel):
    name: str


class ApiKeyPublic(BaseModel):
    id: int
    name: str
    created_at: datetime
    revoked_at: Optional[datetime]


class ApiKeyWithPlaintext(ApiKeyPublic):
    plaintext_key: str


@router.post(
    "",
    response_model=ApiKeyWithPlaintext,
    status_code=status.HTTP_201_CREATED,
)
def create_api_key(
    api_key_in: ApiKeyCreate,
    session: Session = Depends(get_session),
) -> ApiKeyWithPlaintext:
    """
    Bootstrap-friendly: no auth required to create the first key.
    After you have at least one key, you should:
    - Use that key in X-API-Key.
    - Optionally tighten this endpoint to require get_account_id_from_api_key.
    """
    plaintext_key = secrets.token_urlsafe(32)
    key_hash = hash_api_key(plaintext_key)

    api_key = ApiKey(
        account_id=1,
        name=api_key_in.name,
        key_hash=key_hash,
    )
    session.add(api_key)
    session.commit()
    session.refresh(api_key)

    return ApiKeyWithPlaintext(
        id=api_key.id,
        name=api_key.name,
        created_at=api_key.created_at,
        revoked_at=api_key.revoked_at,
        plaintext_key=plaintext_key,
    )


@router.get("", response_model=List[ApiKeyPublic])
def list_api_keys(
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> List[ApiKeyPublic]:
    statement = select(ApiKey).where(ApiKey.account_id == account_id)
    api_keys = session.exec(statement).all()

    return [
        ApiKeyPublic(
            id=key.id,
            name=key.name,
            created_at=key.created_at,
            revoked_at=key.revoked_at,
        )
        for key in api_keys
    ]


@router.post("/{api_key_id}/revoke", response_model=ApiKeyPublic)
def revoke_api_key(
    api_key_id: int,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> ApiKeyPublic:
    api_key = session.get(ApiKey, api_key_id)
    if not api_key or api_key.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found",
        )

    if api_key.revoked_at is None:
        api_key.revoked_at = datetime.utcnow()
        session.add(api_key)
        session.commit()
        session.refresh(api_key)

    return ApiKeyPublic(
        id=api_key.id,
        name=api_key.name,
        created_at=api_key.created_at,
        revoked_at=api_key.revoked_at,
    )
