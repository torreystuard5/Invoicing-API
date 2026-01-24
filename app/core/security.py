from __future__ import annotations

from fastapi import HTTPException, status


async def get_account_id_from_api_key() -> int:
    """
    Temporary no-op auth:
    always returns account_id = 1.
    """
    return 1
