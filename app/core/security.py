# app/core/security.py

from __future__ import annotations
from typing import Optional
from fastapi import Header, HTTPException, status


def hash_api_key(plaintext_key: str) -> str:
    """
    Temporary stub kept only so existing imports keep working.
    Returns the plaintext key unchanged.
    """
    return plaintext_key


async def get_account_id_from_api_key(
    x_rapidapi_key: Optional[str] = Header(default=None, alias="X-RapidAPI-Key"),
) -> int:
    if not x_rapidapi_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "MISSING_API_KEY", "message": "Missing API key"},
        )

    return 1
