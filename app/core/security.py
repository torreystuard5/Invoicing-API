from __future__ import annotations

from fastapi import HTTPException, status


async def get_account_id_from_api_key() -> int:
    """
    Temporary no-op auth.

    - Does NOT look at any headers.
    - Always returns account_id = 1.
    - Never raises 401/INVALID_API_KEY.
    """
    return 1
