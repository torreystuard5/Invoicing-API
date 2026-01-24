from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlmodel import SQLModel, Field


class InvoiceItem(SQLModel, table=True):
    __tablename__ = "invoice_items"

    id: Optional[int] = Field(default=None, primary_key=True)
    invoice_id: int = Field(index=True, foreign_key="invoices.id")
    description: str
    quantity: Decimal
    unit_price: Decimal
    line_total: Decimal

    created_at: datetime = Field(default_factory=datetime.utcnow)
