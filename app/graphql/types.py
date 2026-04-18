"""Tipos GraphQL para el sistema de clínica veterinaria."""

import uuid
import strawberry
from datetime import date, datetime
from typing import Optional


@strawberry.type
class OwnerType:
    id: uuid.UUID
    full_name: str
    phone: str
    email: str
    address: str
    created_at: datetime
    updated_at: datetime


@strawberry.type
class PatientType:
    id: uuid.UUID
    owner_id: uuid.UUID
    name: str
    species: str
    breed: str
    birth_date: date
    created_at: datetime
    updated_at: datetime


@strawberry.type
class AppointmentType:
    id: uuid.UUID
    patient_id: uuid.UUID
    vet_id: uuid.UUID
    start_time: datetime
    reason: str
    status: str
    cancelled_at: Optional[datetime]
    reminder_sent: bool
    created_at: datetime


@strawberry.type
class TreatmentType:
    id: uuid.UUID
    patient_id: uuid.UUID
    name: str
    dose: str
    start_date: date
    duration_days: int
    status: str
    created_at: datetime


@strawberry.type
class ObservationType:
    id: uuid.UUID
    treatment_id: uuid.UUID
    text: str
    recorded_at: datetime


@strawberry.type
class InvoiceItemType:
    id: uuid.UUID
    invoice_id: uuid.UUID
    description: str
    unit_price: float
    quantity: int


@strawberry.type
class InvoiceType:
    id: uuid.UUID
    invoice_number: int
    patient_id: uuid.UUID
    issued_at: datetime
    payment_method: str
    total_amount: float
    items: list[InvoiceItemType]


# ── Input types ───────────────────────────────────────────────────

@strawberry.input
class OwnerInput:
    full_name: str
    phone: str
    email: str
    address: str


@strawberry.input
class OwnerUpdateInput:
    full_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None


@strawberry.input
class PatientInput:
    owner_id: uuid.UUID
    name: str
    species: str
    breed: str
    birth_date: date


@strawberry.input
class AppointmentInput:
    patient_id: uuid.UUID
    vet_id: uuid.UUID
    start_time: datetime
    reason: str


@strawberry.input
class AppointmentUpdateInput:
    patient_id: Optional[uuid.UUID] = None
    vet_id: Optional[uuid.UUID] = None
    start_time: Optional[datetime] = None
    reason: Optional[str] = None


@strawberry.input
class TreatmentInput:
    patient_id: uuid.UUID
    name: str
    dose: str
    start_date: date
    duration_days: int


@strawberry.input
class InvoiceItemInput:
    description: str
    unit_price: float
    quantity: int = 1


@strawberry.input
class InvoiceInput:
    patient_id: uuid.UUID
    payment_method: str
    items: list[InvoiceItemInput]
