from __future__ import annotations

from fastapi import Depends

from app.core.security import get_account_id_from_api_key


# Optional wrapper; routers can use either this or get_account_id_from_api_key directly.
def get_current_account_id(
    account_id: int = Depends(get_account_id_from_api_key),
) -> int:
    return account_id
