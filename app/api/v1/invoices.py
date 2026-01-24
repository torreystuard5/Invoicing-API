from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlmodel import Session, select

from app.core.db import get_session
from app.models.invoice import Invoice

router = APIRouter(prefix="/invoices", tags=["invoices"])


@router.post(
    "",
    response_model=Invoice,
    status_code=status.HTTP_201_CREATED,
)
def create_invoice(
    invoice_in: Invoice,
    session: Session = Depends(get_session),
) -> Invoice:
    invoice = Invoice.from_orm(invoice_in)
    session.add(invoice)
    session.commit()
    session.refresh(invoice)
    return invoice


@router.get(
    "",
    response_model=List[Invoice],
)
def list_invoices(
    session: Session = Depends(get_session),
) -> List[Invoice]:
    return session.exec(select(Invoice)).all()


@router.get(
    "/{invoice_id}",
    response_model=Invoice,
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
    response_model=Invoice,
)
def update_invoice(
    invoice_id: int,
    invoice_in: Invoice,
    session: Session = Depends(get_session),
) -> Invoice:
    invoice = session.get(Invoice, invoice_id)
    if not invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")

    update_data = invoice_in.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(invoice, key, value)

    session.add(invoice)
    session.commit()
    session.refresh(invoice)
    return invoice


@router.delete(
    "/{invoice_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_invoice(
    invoice_id: int,
    session: Session = Depends(get_session),
) -> Response:
    invoice = session.get(Invoice, invoice_id)
    if invoice:
        session.delete(invoice)
        session.commit()
    # Always return an empty 204 response (no body)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
