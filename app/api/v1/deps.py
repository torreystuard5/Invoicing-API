from __future__ import annotations

from fastapi import Depends

from app.core.security import get_account_id_from_api_key


# Re-export the auth dependency so routers can depend on it from here.
# Example usage in routers:
#   account_id: int = Depends(get_account_id_from_api_key)
#
# This keeps a consistent import path across the app.
def get_current_account_id(
    account_id: int = Depends(get_account_id_from_api_key),
) -> int:
    return account_id
