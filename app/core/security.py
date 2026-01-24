from __future__ import annotations

from typing import Optional

from fastapi import Header, HTTPException, status


async def get_account_id_from_api_key(
    x_rapidapi_key: Optional[str] = Header(default=None, alias="X-RapidAPI-Key"),
) -> int:
    """
    Temporary security dependency that trusts RapidAPI's consumer key.
    """
    if not x_rapidapi_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "MISSING_API_KEY", "message": "Missing API key"},
        )

    return 1
