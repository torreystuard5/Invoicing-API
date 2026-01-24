from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.db import get_session
from app.models.invoice import Invoice, InvoiceCreate, InvoiceRead, InvoiceUpdate

router = APIRouter(prefix="/invoices", tags=["invoices"])


@router.post(
    "",
    response_model=InvoiceRead,
    status_code=status.HTTP_201_CREATED,
)
def create_invoice(
    invoice_in: InvoiceCreate,
    session: Session = Depends(get_session),
) -> Invoice:
    invoice = Invoice.from_orm(invoice_in)
    session.add(invoice)
    session.commit()
    session.refresh(invoice)
    return invoice


@router.get(
    "",
    response_model=List[InvoiceRead],
)
def list_invoices(
    session: Session = Depends(get_session),
) -> List[Invoice]:
    invoices = session.exec(select(Invoice)).all()
    return invoices


@router.get(
    "/{invoice_id}",
    response_model=InvoiceRead,
)
def get_invoice(
    invoice_id: int,
    session: Session = Depends(get_session),
) -> Invoice:
    invoice = session.get(Invoice, invoice_id)
    if not invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")
    return invoice


@router.patch(
    "/{invoice_id}",
    response_model=InvoiceRead,
)
def update_invoice(
    invoice_id: int,
    invoice_in: InvoiceUpdate,
    session: Session = Depends(get_session),
) -> Invoice:
    invoice = session.get(Invoice, invoice_id)
    if not invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")

    invoice_data = invoice_in.dict(exclude_unset=True)
    for key, value in invoice_data.items():
        setattr(invoice, key, value)

    session.add(invoice)
    session.commit()
    session.refresh(invoice)
    return invoice


@router.delete(
    "/{invoice_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_invoice(
    invoice_id: int,
    session: Session = Depends(get_session),
) -> None:
    invoice = session.get(Invoice, invoice_id)
    if not invoice:
        # 204 must not have a body; just return if it's already gone
        return

    session.delete(invoice)
    session.commit()
    # Explicit None to make it clear there's no response body
    return
