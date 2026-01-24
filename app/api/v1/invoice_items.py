from __future__ import annotations

from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import Session, select

from app.core.db import get_session
from app.core.security import get_account_id_from_api_key
from app.models.invoice import Invoice
from app.models.invoice_item import InvoiceItem

router = APIRouter(prefix="/invoices", tags=["invoice-items"])


class InvoiceItemCreate(BaseModel):
    description: str
    quantity: Decimal
    unit_price: Decimal
    line_total: Optional[Decimal] = None


class InvoiceItemOut(BaseModel):
    id: int
    invoice_id: int
    description: str
    quantity: Decimal
    unit_price: Decimal
    line_total: Decimal


@router.post(
    "/{invoice_id}/items",
    response_model=InvoiceItemOut,
    status_code=status.HTTP_201_CREATED,
)
def create_invoice_item(
    invoice_id: int,
    item_in: InvoiceItemCreate,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> InvoiceItemOut:
    invoice = session.get(Invoice, invoice_id)
    if not invoice or invoice.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    line_total = item_in.line_total
    if line_total is None:
        line_total = item_in.quantity * item_in.unit_price

    item = InvoiceItem(
        invoice_id=invoice_id,
        description=item_in.description,
        quantity=item_in.quantity,
        unit_price=item_in.unit_price,
        line_total=line_total,
    )
    session.add(item)
    session.commit()
    session.refresh(item)

    return InvoiceItemOut(
        id=item.id,
        invoice_id=item.invoice_id,
        description=item.description,
        quantity=item.quantity,
        unit_price=item.unit_price,
        line_total=item.line_total,
    )


@router.get(
    "/{invoice_id}/items",
    response_model=List[InvoiceItemOut],
)
def list_invoice_items(
    invoice_id: int,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> List[InvoiceItemOut]:
    invoice = session.get(Invoice, invoice_id)
    if not invoice or invoice.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    statement = select(InvoiceItem).where(InvoiceItem.invoice_id == invoice_id)
    items = session.exec(statement).all()

    return [
        InvoiceItemOut(
            id=item.id,
            invoice_id=item.invoice_id,
            description=item.description,
            quantity=item.quantity,
            unit_price=item.unit_price,
            line_total=item.line_total,
        )
        for item in items
    ]
