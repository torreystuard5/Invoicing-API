from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import List

import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.db import get_session
from app.core.security import get_account_id_from_api_key
from app.models.invoice import (
    Invoice,
    InvoiceCreate,
    InvoiceUpdate,
    InvoicePublic,
)
from app.models.invoice_item import InvoiceItem
from app.models.payment import Payment

router = APIRouter(prefix="/invoices", tags=["invoices"])


@router.post(
    "",
    response_model=InvoicePublic,
    status_code=status.HTTP_201_CREATED,
)
def create_invoice(
    invoice_in: InvoiceCreate,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> InvoicePublic:
    if invoice_in.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot create invoice for another account",
        )

    invoice = Invoice.from_orm(invoice_in)
    session.add(invoice)
    session.commit()
    session.refresh(invoice)
    return InvoicePublic.from_orm(invoice)


@router.get("", response_model=List[InvoicePublic])
def list_invoices(
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> List[InvoicePublic]:
    statement = select(Invoice).where(Invoice.account_id == account_id)
    invoices = session.exec(statement).all()
    return [InvoicePublic.from_orm(inv) for inv in invoices]


@router.get("/{invoice_id}", response_model=InvoicePublic)
def get_invoice(
    invoice_id: int,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> InvoicePublic:
    invoice = session.get(Invoice, invoice_id)
    if not invoice or invoice.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )
    return InvoicePublic.from_orm(invoice)


@router.patch("/{invoice_id}", response_model=InvoicePublic)
def update_invoice(
    invoice_id: int,
    invoice_in: InvoiceUpdate,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> InvoicePublic:
    invoice = session.get(Invoice, invoice_id)
    if not invoice or invoice.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    data = invoice_in.dict(exclude_unset=True)
    for key, value in data.items():
        setattr(invoice, key, value)
    invoice.updated_at = datetime.utcnow()

    session.add(invoice)
    session.commit()
    session.refresh(invoice)
    return InvoicePublic.from_orm(invoice)


@router.delete(
    "/{invoice_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_invoice(
    invoice_id: int,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> None:
    invoice = session.get(Invoice, invoice_id)
    if not invoice or invoice.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )
    session.delete(invoice)
    session.commit()
    return None


@router.post(
    "/{invoice_id}/publish",
    response_model=InvoicePublic,
)
def publish_invoice(
    invoice_id: int,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> InvoicePublic:
    """
    Generate (or reuse) a public token for this invoice so you can share
    /public/invoices/{token} with your customer without auth.
    """
    invoice = session.get(Invoice, invoice_id)
    if not invoice or invoice.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    if not invoice.public_token:
        # 32-byte URL-safe token: long enough to be unguessable
        invoice.public_token = secrets.token_urlsafe(32)
        invoice.updated_at = datetime.utcnow()
        session.add(invoice)
        session.commit()
        session.refresh(invoice)

    return InvoicePublic.from_orm(invoice)
