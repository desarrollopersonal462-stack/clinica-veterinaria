"""Schemas Pydantic para las entidades Invoice e InvoiceItem."""

import uuid
from datetime import datetime

from pydantic import BaseModel


class InvoiceItemCreate(BaseModel):
    description: str
    unit_price: float
    quantity: int = 1


class InvoiceCreate(BaseModel):
    patient_id: uuid.UUID
    payment_method: str
    items: list[InvoiceItemCreate]


class InvoiceItemResponse(BaseModel):
    id: uuid.UUID
    invoice_id: uuid.UUID
    description: str
    unit_price: float
    quantity: int

    model_config = {"from_attributes": True}


class InvoiceResponse(BaseModel):
    id: uuid.UUID
    invoice_number: int
    patient_id: uuid.UUID
    issued_at: datetime
    payment_method: str
    total_amount: float
    items: list[InvoiceItemResponse]

    model_config = {"from_attributes": True}
