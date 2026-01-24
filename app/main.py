from __future__ import annotations

from fastapi import FastAPI, APIRouter

from app.api.v1.customers import router as customers_router
from app.api.v1.invoices import router as invoices_router
from app.api.v1.api_keys import router as api_keys_router
from app.api.public_invoices import router as public_invoices_router
from app.core.db import create_db_and_tables
from app.core.config import settings


def create_app() -> FastAPI:
    # Docs only in non-production
    docs_url = "/docs" if settings.app_env != "production" else None
    redoc_url = "/redoc" if settings.app_env != "production" else None
    openapi_url = "/openapi.json" if settings.app_env != "production" else None

    app = FastAPI(
        title="Invoicing API",
        version="1.0.0",
        docs_url=docs_url,
        redoc_url=redoc_url,
        openapi_url=openapi_url,
    )

    # Create DB/tables on startup
    create_db_and_tables()

    # Versioned API
    api_v1 = APIRouter(prefix="/v1")
    api_v1.include_router(customers_router)
    api_v1.include_router(invoices_router)
    api_v1.include_router(api_keys_router)
    app.include_router(api_v1)

    # Public, unauthenticated routes (no /v1 prefix)
    app.include_router(public_invoices_router)

    return app


app = create_app()
