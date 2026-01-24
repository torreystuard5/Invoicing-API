from __future__ import annotations

from fastapi import APIRouter, status

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


@router.post(
    "",
    status_code=status.HTTP_200_OK,
)
def noop_create_api_key() -> dict:
    """
    Temporary stub.

    This endpoint exists only so the old /v1/api-keys route still appears
    in docs and doesn't break imports. It does NOT create or validate keys,
    because security is currently handled entirely by X-RapidAPI-Key.
    """
    return {
        "detail": {
            "code": "API_KEYS_DISABLED",
            "message": "API key management is disabled; use your RapidAPI key.",
        }
    }


@router.get(
    "",
    status_code=status.HTTP_200_OK,
)
def noop_list_api_keys() -> dict:
    """
    Temporary stub list endpoint.
    """
    return {
        "items": [],
        "total": 0,
    }
