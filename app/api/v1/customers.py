from __future__ import annotations

from typing import Optional, Any, Dict, List

from fastapi import APIRouter, Depends, Query, HTTPException, status
from pydantic import BaseModel
from sqlmodel import Session, select

from app.core.db import get_session
from app.api.v1.deps import get_account_id_from_api_key

from app.models.customer import Customer

router = APIRouter(prefix="/customers", tags=["customers"])


# ---------- SCHEMAS ----------

class CustomerCreate(BaseModel):
    name: str
    email: str
    business_name: Optional[str] = None
    tax_id: Optional[str] = None
    address: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    business_name: Optional[str] = None
    tax_id: Optional[str] = None
    address: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class CustomerPublic(BaseModel):
    id: int
    name: str
    email: str
    business_name: Optional[str] = None
    tax_id: Optional[str] = None
    address: Optional[str] = None
    metadata: Dict[str, Any]


class PaginatedCustomers(BaseModel):
    items: List[CustomerPublic]
    total: int
    limit: int
    offset: int


def to_public(customer: Customer) -> CustomerPublic:
    return CustomerPublic(
        id=customer.id,
        name=customer.name,
        email=customer.email,
        business_name=customer.business_name,
        tax_id=customer.tax_id,
        address=customer.address,
        metadata=customer.metadata_ or {},
    )


# ---------- ROUTES ----------

@router.post(
    "",
    response_model=CustomerPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_customer(
    *,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
    payload: CustomerCreate,
):
    db_customer = Customer(
        account_id=account_id,
        name=payload.name,
        email=payload.email,
        business_name=payload.business_name,
        tax_id=payload.tax_id,
        address=payload.address,
        metadata_=payload.metadata or {},
    )

    session.add(db_customer)
    session.commit()
    session.refresh(db_customer)

    return to_public(db_customer)


@router.get("", response_model=PaginatedCustomers)
def list_customers(
    *,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    search: str | None = None,
):
    query = select(Customer).where(Customer.account_id == account_id)

    if search:
        like = f"%{search}%"
        query = query.where(
            (Customer.name.ilike(like)) | (Customer.email.ilike(like))
        )

    total_ids = session.exec(
        query.with_only_columns(Customer.id).order_by(None)
    ).all()
    total_count = len(total_ids)

    customers = session.exec(
        query.order_by(Customer.id.desc()).offset(offset).limit(limit)
    ).all()

    items = [to_public(c) for c in customers]

    return PaginatedCustomers(
        items=items,
        total=total_count,
        limit=limit,
        offset=offset,
    )


@router.get("/{customer_id}", response_model=CustomerPublic)
def get_customer(
    *,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
    customer_id: int,
):
    customer = session.get(Customer, customer_id)

    if not customer or customer.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "CUSTOMER_NOT_FOUND", "message": "Customer not found"},
        )

    return to_public(customer)


@router.patch("/{customer_id}", response_model=CustomerPublic)
def update_customer(
    *,
    session: Session = Depends(get_session),
    account_id: int = Depends(get_account_id_from_api_key),
    customer_id: int,
    payload: CustomerUpdate,
):
    customer = session.get(Customer, customer_id)

    if not customer or customer.account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "CUSTOMER_NOT_FOUND", "message": "Customer not found"},
        )

    data = payload.dict(exclude_unset=True)

    if "metadata" in data:
        customer.metadata_ = data.pop("metadata") or {}

    for field, value in data.items():
        setattr(customer, field, value)

    session.add(customer)
    session.commit()
    session.refresh(customer)

    return to_public(customer)
