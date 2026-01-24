from __future__ import annotations

from datetime import datetime, date
from decimal import Decimal
from typing import Optional

from sqlmodel import SQLModel, Field


class InvoiceBase(SQLModel):
    account_id: int = Field(index=True)
    customer_id: int = Field(index=True)
    currency: str = Field(default="USD", max_length=3)
    status: str = Field(default="draft", index=True)
    issue_date: date
    due_date: Optional[date] = None
    notes: Optional[str] = None

    subtotal: Decimal = Field(default=Decimal("0.00"))
    tax_amount: Decimal = Field(default=Decimal("0.00"))
    total_amount: Decimal = Field(default=Decimal("0.00"))
    amount_paid: Decimal = Field(default=Decimal("0.00"))
    amount_due: Decimal = Field(default=Decimal("0.00"))

    public_token: Optional[str] = Field(default=None, index=True)


class Invoice(InvoiceBase, table=True):
    __tablename__ = "invoices"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class InvoiceCreate(InvoiceBase):
    pass


class InvoiceUpdate(SQLModel):
    status: Optional[str] = None
    issue_date: Optional[date] = None
    due_date: Optional[date] = None
    notes: Optional[str] = None

    subtotal: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    total_amount: Optional[Decimal] = None
    amount_paid: Optional[Decimal] = None
    amount_due: Optional[Decimal] = None


class InvoicePublic(SQLModel):
    id: int
    customer_id: int
    currency: str
    status: str
    issue_date: date
    due_date: Optional[date]
    notes: Optional[str]

    subtotal: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    amount_paid: Decimal
    amount_due: Decimal

    created_at: datetime
    updated_at: datetime

    public_token: Optional[str] = None
