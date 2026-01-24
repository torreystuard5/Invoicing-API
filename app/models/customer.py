from __future__ import annotations

from typing import Optional

from sqlmodel import Field

from .base import BaseTable


class Customer(BaseTable, table=True):
    __tablename__ = "customers"

    name: str
    email: str
    business_name: Optional[str] = None
    tax_id: Optional[str] = None
    address: Optional[str] = None

    # Temporarily no relationship fields to avoid typing issues
    # invoices will be added later in a safer way
