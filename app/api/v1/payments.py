from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import Session, select

from app.core.db import get_session
from app.core.security import get_account_id_from_api_key
from app.models.invoice import Invoice
from app.models.payment import Payment

router = APIRouter(prefix="/invoices", tags=["payments"])


class PaymentCreate(BaseModel):
    amount: Decimal
    paid_at: datetime


class PaymentOut(BaseModel):
    id: int
    invoice_id: int
    amount: Decimal
    paid_at: datetime
    created_at: datetime


@router.post(
    "/{invoice_id}/payments",
    response_model=PaymentOut,
    status_code=status.HTTP_201_CREATED,
)
def create_payment(
    invoice_id: int,
    payment_in: PaymentCreate,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> PaymentOut:
    invoice = session.get(Invoice, invoice_id)
    if not invoice or invoice.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    payment = Payment(
        invoice_id=invoice_id,
        amount=payment_in.amount,
        paid_at=payment_in.paid_at,
    )
    session.add(payment)

    # Update invoice amounts if you want to track amount_paid/amount_due here
    invoice.amount_paid = invoice.amount_paid + payment_in.amount
    invoice.amount_due = invoice.total_amount - invoice.amount_paid
    session.add(invoice)

    session.commit()
    session.refresh(payment)

    return PaymentOut(
        id=payment.id,
        invoice_id=payment.invoice_id,
        amount=payment.amount,
        paid_at=payment.paid_at,
        created_at=payment.created_at,
    )


@router.get(
    "/{invoice_id}/payments",
    response_model=List[PaymentOut],
)
def list_payments(
    invoice_id: int,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
) -> List[PaymentOut]:
    invoice = session.get(Invoice, invoice_id)
    if not invoice or invoice.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    statement = select(Payment).where(Payment.invoice_id == invoice_id)
    payments = session.exec(statement).all()

    return [
        PaymentOut(
            id=p.id,
            invoice_id=p.invoice_id,
            amount=p.amount,
            paid_at=p.paid_at,
            created_at=p.created_at,
        )
        for p in payments
    ]
