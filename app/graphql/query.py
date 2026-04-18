"""Queries GraphQL — operaciones de lectura."""

import uuid
import strawberry
from datetime import date
from typing import Optional
from sqlalchemy.orm import Session

from app.graphql.types import (
    OwnerType, PatientType, AppointmentType,
    TreatmentType, ObservationType, InvoiceType, InvoiceItemType,
)
from app.models.owner import Owner
from app.models.patient import Patient
from app.models.appointment import Appointment, AppointmentStatus
from app.models.treatment import Treatment, TreatmentObservation
from app.models.invoice import Invoice
from app.database import SessionLocal


def _db() -> Session:
    return SessionLocal()


def _owner_to_type(o: Owner) -> OwnerType:
    return OwnerType(
        id=o.id, full_name=o.full_name, phone=o.phone,
        email=o.email, address=o.address,
        created_at=o.created_at, updated_at=o.updated_at,
    )


def _patient_to_type(p: Patient) -> PatientType:
    return PatientType(
        id=p.id, owner_id=p.owner_id, name=p.name,
        species=p.species, breed=p.breed, birth_date=p.birth_date,
        created_at=p.created_at, updated_at=p.updated_at,
    )


def _appt_to_type(a: Appointment) -> AppointmentType:
    return AppointmentType(
        id=a.id, patient_id=a.patient_id, vet_id=a.vet_id,
        start_time=a.start_time, reason=a.reason,
        status=a.status.value, cancelled_at=a.cancelled_at,
        reminder_sent=a.reminder_sent, created_at=a.created_at,
    )


def _treatment_to_type(t: Treatment) -> TreatmentType:
    return TreatmentType(
        id=t.id, patient_id=t.patient_id, name=t.name,
        dose=t.dose, start_date=t.start_date,
        duration_days=t.duration_days, status=t.status.value,
        created_at=t.created_at,
    )


def _invoice_to_type(inv: Invoice) -> InvoiceType:
    return InvoiceType(
        id=inv.id, invoice_number=inv.invoice_number,
        patient_id=inv.patient_id, issued_at=inv.issued_at,
        payment_method=inv.payment_method,
        total_amount=float(inv.total_amount),
        items=[
            InvoiceItemType(
                id=item.id, invoice_id=item.invoice_id,
                description=item.description,
                unit_price=float(item.unit_price),
                quantity=item.quantity,
            )
            for item in inv.items
        ],
    )


@strawberry.type
class Query:

    @strawberry.field(description="Lista todos los propietarios")
    def owners(self) -> list[OwnerType]:
        db = _db()
        try:
            return [_owner_to_type(o) for o in db.query(Owner).all()]
        finally:
            db.close()

    @strawberry.field(description="Obtiene un propietario por ID")
    def owner(self, id: uuid.UUID) -> Optional[OwnerType]:
        db = _db()
        try:
            o = db.query(Owner).filter(Owner.id == id).first()
            return _owner_to_type(o) if o else None
        finally:
            db.close()

    @strawberry.field(description="Lista todos los pacientes")
    def patients(self) -> list[PatientType]:
        db = _db()
        try:
            return [_patient_to_type(p) for p in db.query(Patient).all()]
        finally:
            db.close()

    @strawberry.field(description="Pacientes de un propietario")
    def patients_by_owner(self, owner_id: uuid.UUID) -> list[PatientType]:
        db = _db()
        try:
            rows = db.query(Patient).filter(Patient.owner_id == owner_id).all()
            return [_patient_to_type(p) for p in rows]
        finally:
            db.close()

    @strawberry.field(description="Lista todas las citas")
    def appointments(self) -> list[AppointmentType]:
        db = _db()
        try:
            return [_appt_to_type(a) for a in db.query(Appointment).all()]
        finally:
            db.close()

    @strawberry.field(description="Agenda de un veterinario en una fecha")
    def agenda(self, vet_id: uuid.UUID, target_date: date) -> list[AppointmentType]:
        db = _db()
        try:
            from sqlalchemy import cast
            from sqlalchemy.types import Date
            rows = (
                db.query(Appointment)
                .filter(
                    Appointment.vet_id == vet_id,
                    Appointment.status == AppointmentStatus.confirmed,
                    cast(Appointment.start_time, Date) == target_date,
                )
                .order_by(Appointment.start_time)
                .all()
            )
            return [_appt_to_type(a) for a in rows]
        finally:
            db.close()

    @strawberry.field(description="Tratamientos activos de un paciente")
    def active_treatments(self, patient_id: uuid.UUID) -> list[TreatmentType]:
        db = _db()
        try:
            from datetime import date as date_cls, timedelta
            today = date_cls.today()
            rows = db.query(Treatment).filter(Treatment.patient_id == patient_id).all()
            active = [t for t in rows if t.start_date + timedelta(days=t.duration_days) > today]
            return [_treatment_to_type(t) for t in active]
        finally:
            db.close()

    @strawberry.field(description="Observaciones de un tratamiento")
    def observations(self, treatment_id: uuid.UUID) -> list[ObservationType]:
        db = _db()
        try:
            rows = db.query(TreatmentObservation).filter(
                TreatmentObservation.treatment_id == treatment_id
            ).all()
            return [
                ObservationType(
                    id=o.id, treatment_id=o.treatment_id,
                    text=o.text, recorded_at=o.recorded_at,
                )
                for o in rows
            ]
        finally:
            db.close()

    @strawberry.field(description="Lista todas las facturas")
    def invoices(self) -> list[InvoiceType]:
        db = _db()
        try:
            return [_invoice_to_type(inv) for inv in db.query(Invoice).all()]
        finally:
            db.close()

    @strawberry.field(description="Obtiene una factura por ID")
    def invoice(self, id: uuid.UUID) -> Optional[InvoiceType]:
        db = _db()
        try:
            inv = db.query(Invoice).filter(Invoice.id == id).first()
            return _invoice_to_type(inv) if inv else None
        finally:
            db.close()
