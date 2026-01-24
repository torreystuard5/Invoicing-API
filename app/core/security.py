from __future__ import annotations

from typing import Optional

from fastapi import Header, HTTPException, status


async def get_account_id_from_api_key(
    x_rapidapi_key: Optional[str] = Header(default=None, alias="X-RapidAPI-Key"),
) -> int:
    """
    Temporary security dependency that only checks that X-RapidAPI-Key exists.
    It does NOT validate the key value at all.
    """
    if x_rapidapi_key is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "MISSING_API_KEY", "message": "Missing API key"},
        )

    # No validation at all; any non-empty key is accepted.
    return 1
