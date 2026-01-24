from __future__ import annotations

from typing import Optional

from fastapi import Header, HTTPException, status


async def get_account_id_from_api_key(
    x_rapidapi_key: Optional[str] = Header(default=None, alias="X-RapidAPI-Key"),
) -> int:
    """
    Temporary security dependency that trusts RapidAPI's consumer key.

    - Reads X-RapidAPI-Key from the incoming request.
    - If missing, returns 401.
    - If present, maps all traffic to a single account_id (1 for now).

    Later, you can replace this with real per-account logic without
    changing the endpoints that depend on it.
    """
    if not x_rapidapi_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "MISSING_API_KEY", "message": "Missing API key"},
        )

    # For now, every valid RapidAPI caller is treated as account_id=1.
    return 1
