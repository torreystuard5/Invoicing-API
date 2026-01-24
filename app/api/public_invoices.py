from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import HTMLResponse
from sqlmodel import Session, select, SQLModel

from app.core.db import get_session
from app.models.invoice import Invoice
from app.models.invoice_item import InvoiceItem
from app.models.payment import Payment

router = APIRouter(prefix="/public/invoices", tags=["public-invoices"])


class PublicInvoiceItemOut(SQLModel):
    description: str
    quantity: Decimal
    unit_price: Decimal
    line_total: Decimal


class PublicPaymentOut(SQLModel):
    amount: Decimal
    paid_at: date


class PublicInvoiceOut(SQLModel):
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

    items: List[PublicInvoiceItemOut]
    payments: List[PublicPaymentOut]


@router.get("/{token}", response_model=PublicInvoiceOut)
def get_public_invoice(
    token: str,
    session: Session = Depends(get_session),
) -> PublicInvoiceOut:
    invoice = session.exec(
        select(Invoice).where(Invoice.public_token == token)
    ).first()

    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    items = session.exec(
        select(InvoiceItem).where(InvoiceItem.invoice_id == invoice.id)
    ).all()

    payments = session.exec(
        select(Payment).where(Payment.invoice_id == invoice.id)
    ).all()

    return PublicInvoiceOut(
        currency=invoice.currency,
        status=invoice.status,
        issue_date=invoice.issue_date,
        due_date=invoice.due_date,
        notes=invoice.notes,
        subtotal=invoice.subtotal,
        tax_amount=invoice.tax_amount,
        total_amount=invoice.total_amount,
        amount_paid=invoice.amount_paid,
        amount_due=invoice.amount_due,
        items=[
            PublicInvoiceItemOut(
                description=i.description,
                quantity=i.quantity,
                unit_price=i.unit_price,
                line_total=i.line_total,
            )
            for i in items
        ],
        payments=[
            PublicPaymentOut(
                amount=p.amount,
                paid_at=p.paid_at,
            )
            for p in payments
        ],
    )


@router.get("/{token}/html", response_class=HTMLResponse)
def get_public_invoice_html(
    token: str,
    session: Session = Depends(get_session),
) -> HTMLResponse:
    invoice = session.exec(
        select(Invoice).where(Invoice.public_token == token)
    ).first()

    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    items = session.exec(
        select(InvoiceItem).where(InvoiceItem.invoice_id == invoice.id)
    ).all()

    payments = session.exec(
        select(Payment).where(Payment.invoice_id == invoice.id)
    ).all()

    html_items = "".join(
        f"<tr><td>{i.description}</td><td>{i.quantity}</td>"
        f"<td>{i.unit_price}</td><td>{i.line_total}</td></tr>"
        for i in items
    )

    html_payments = "".join(
        f"<tr><td>{p.paid_at.date()}</td><td>{p.amount}</td></tr>"
        for p in payments
    )

    html_content = f"""
    <html>
      <head>
        <title>Invoice</title>
        <meta charset="utf-8" />
        <style>
          body {{ font-family: system-ui, sans-serif; max-width: 720px; margin: 2rem auto; }}
          h1 {{ margin-bottom: 0.25rem; }}
          h2 {{ margin-top: 2rem; }}
          .muted {{ color: #666; font-size: 0.9rem; }}
          .company {{ margin-bottom: 1.5rem; }}
          table {{ width: 100%; border-collapse: collapse; margin-top: 1rem; }}
          th, td {{ border-bottom: 1px solid #eee; padding: 0.5rem; text-align: left; }}
          th {{ background: #fafafa; }}
          .right {{ text-align: right; }}
          .totals td {{ border: none; }}
        </style>
      </head>
      <body>
        <div class="company">
          <h1>SP Software Solutions LLC</h1>
          <div class="muted">
            spsoftwaresolutionsllc@gmail.com
          </div>
        </div>

        <h2>Invoice</h2>
        <div class="muted">
          Status: {invoice.status}<br/>
          Issue date: {invoice.issue_date} | Due date: {invoice.due_date or "-"}
        </div>

        <h2>Summary</h2>
        <table class="totals">
          <tr><td>Subtotal</td><td class="right">{invoice.subtotal}</td></tr>
          <tr><td>Tax</td><td class="right">{invoice.tax_amount}</td></tr>
          <tr><td>Total</td><td class="right"><strong>{invoice.total_amount}</strong></td></tr>
          <tr><td>Amount paid</td><td class="right">{invoice.amount_paid}</td></tr>
          <tr><td>Amount due</td><td class="right"><strong>{invoice.amount_due}</strong></td></tr>
        </table>

        <h2>Items</h2>
        <table>
          <tr>
            <th>Description</th>
            <th>Qty</th>
            <th>Unit price</th>
            <th>Line total</th>
          </tr>
          {html_items or "<tr><td colspan='4'>No items</td></tr>"}
        </table>

        <h2>Payments</h2>
        <table>
          <tr>
            <th>Date</th>
            <th>Amount</th>
          </tr>
          {html_payments or "<tr><td colspan='2'>No payments</td></tr>"}
        </table>

        <p class="muted">{invoice.notes or ""}</p>
      </body>
    </html>
    """

    return HTMLResponse(content=html_content, status_code=200)
