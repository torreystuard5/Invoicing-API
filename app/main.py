from __future__ import annotations

from fastapi import FastAPI, APIRouter

from app.api.v1.customers import router as customers_router
from app.api.v1.invoices import router as invoices_router
from app.api.v1.api_keys import router as api_keys_router
from app.api.public_invoices import router as public_invoices_router
from app.core.db import create_db_and_tables


def create_app() -> FastAPI:
    # Ensure tables exist
    create_db_and_tables()

    app = FastAPI(
        title="Invoicing API",
        version="1.0.0",
    )

    # Simple root so / returns 200 instead of 404
    @app.get("/")
    def read_root():
        return {"status": "ok"}

    # Grouped v1 routes
    api_v1 = APIRouter(prefix="/v1")
    api_v1.include_router(customers_router)
    api_v1.include_router(invoices_router)
    api_v1.include_router(api_keys_router)

    app.include_router(api_v1)

    # Public routes without /v1 prefix
    app.include_router(public_invoices_router)

    return app


app = create_app()
