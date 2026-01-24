from fastapi import Depends, Header, HTTPException, status
from typing import Optional

async def get_account_id_from_api_key(
    x_rapidapi_key: Optional[str] = Header(default=None, alias="X-RapidAPI-Key"),
) -> int:
    if not x_rapidapi_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "MISSING_API_KEY", "message": "Missing API key"},
        )

    # For now, trust RapidAPI's key and just map all traffic to a single account.
    # Replace `1` with whatever default account_id you want.
    return 1
