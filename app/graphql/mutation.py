"""Mutations GraphQL — operaciones de escritura."""

import uuid
import strawberry
from datetime import datetime, timezone

from app.graphql.types import (
    OwnerType, PatientType, AppointmentType,
    TreatmentType, ObservationType, InvoiceType, InvoiceItemType,
    OwnerInput, OwnerUpdateInput, PatientInput,
    AppointmentInput, AppointmentUpdateInput,
    TreatmentInput, InvoiceInput,
)
from app.graphql.query import (
    _owner_to_type, _patient_to_type, _appt_to_type,
    _treatment_to_type, _invoice_to_type, _db,
)
from app.models.owner import Owner
from app.models.patient import Patient
from app.models.appointment import Appointment, AppointmentStatus
from app.models.treatment import Treatment, TreatmentObservation
from app.models.invoice import Invoice, InvoiceItem
from app.exceptions import (
    ValidationError, DuplicateEmailError, NotFoundError,
    OwnerNotFoundError, PatientNotFoundError,
    ScheduleConflictError, EmptyServicesError,
)


@strawberry.type
class Mutation:

    # ── Propietarios ──────────────────────────────────────────────

    @strawberry.mutation(description="Registra un nuevo propietario")
    def register_owner(self, data: OwnerInput) -> OwnerType:
        db = _db()
        try:
            if not all([data.full_name, data.phone, data.email, data.address]):
                raise ValidationError("Campos obligatorios faltantes")
            if db.query(Owner).filter(Owner.email == data.email).first():
                raise DuplicateEmailError()
            owner = Owner(
                id=uuid.uuid4(),
                full_name=data.full_name, phone=data.phone,
                email=data.email, address=data.address,
            )
            db.add(owner)
            db.commit()
            db.refresh(owner)
            return _owner_to_type(owner)
        finally:
            db.close()

    @strawberry.mutation(description="Actualiza datos de un propietario")
    def update_owner(self, id: uuid.UUID, data: OwnerUpdateInput) -> OwnerType:
        db = _db()
        try:
            owner = db.query(Owner).filter(Owner.id == id).first()
            if not owner:
                raise NotFoundError(f"Propietario {id} no encontrado")
            for field in ["full_name", "phone", "email", "address"]:
                val = getattr(data, field)
                if val is not None:
                    setattr(owner, field, val)
            owner.updated_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(owner)
            return _owner_to_type(owner)
        finally:
            db.close()

    # ── Pacientes ─────────────────────────────────────────────────

    @strawberry.mutation(description="Registra un nuevo paciente")
    def register_patient(self, data: PatientInput) -> PatientType:
        db = _db()
        try:
            if not db.query(Owner).filter(Owner.id == data.owner_id).first():
                raise OwnerNotFoundError()
            patient = Patient(
                id=uuid.uuid4(),
                owner_id=data.owner_id, name=data.name,
                species=data.species, breed=data.breed,
                birth_date=data.birth_date,
            )
            db.add(patient)
            db.commit()
            db.refresh(patient)
            return _patient_to_type(patient)
        finally:
            db.close()

    # ── Citas ─────────────────────────────────────────────────────

    @strawberry.mutation(description="Programa una nueva cita")
    def schedule_appointment(self, data: AppointmentInput) -> AppointmentType:
        db = _db()
        try:
            conflict = db.query(Appointment).filter(
                Appointment.vet_id == data.vet_id,
                Appointment.start_time == data.start_time,
                Appointment.status == AppointmentStatus.confirmed,
            ).first()
            if conflict:
                raise ScheduleConflictError()
            appt = Appointment(
                id=uuid.uuid4(),
                patient_id=data.patient_id, vet_id=data.vet_id,
                start_time=data.start_time, reason=data.reason,
                status=AppointmentStatus.confirmed,
            )
            db.add(appt)
            db.commit()
            db.refresh(appt)
            return _appt_to_type(appt)
        finally:
            db.close()

    @strawberry.mutation(description="Cancela una cita (idempotente)")
    def cancel_appointment(self, id: uuid.UUID) -> AppointmentType:
        db = _db()
        try:
            appt = db.query(Appointment).filter(Appointment.id == id).first()
            if not appt:
                raise NotFoundError(f"Cita {id} no encontrada")
            if appt.status != AppointmentStatus.cancelled:
                appt.status = AppointmentStatus.cancelled
                appt.cancelled_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(appt)
            return _appt_to_type(appt)
        finally:
            db.close()

    # ── Tratamientos ──────────────────────────────────────────────

    @strawberry.mutation(description="Registra un tratamiento")
    def register_treatment(self, data: TreatmentInput) -> TreatmentType:
        db = _db()
        try:
            if data.duration_days < 1:
                raise ValidationError("duration_days debe ser >= 1", fields=["duration_days"])
            treatment = Treatment(
                id=uuid.uuid4(),
                patient_id=data.patient_id, name=data.name,
                dose=data.dose, start_date=data.start_date,
                duration_days=data.duration_days,
            )
            db.add(treatment)
            db.commit()
            db.refresh(treatment)
            return _treatment_to_type(treatment)
        finally:
            db.close()

    @strawberry.mutation(description="Agrega una observación a un tratamiento")
    def add_observation(self, treatment_id: uuid.UUID, text: str) -> ObservationType:
        db = _db()
        try:
            if not db.query(Treatment).filter(Treatment.id == treatment_id).first():
                raise NotFoundError(f"Tratamiento {treatment_id} no encontrado")
            obs = TreatmentObservation(
                id=uuid.uuid4(), treatment_id=treatment_id, text=text,
            )
            db.add(obs)
            db.commit()
            db.refresh(obs)
            return ObservationType(
                id=obs.id, treatment_id=obs.treatment_id,
                text=obs.text, recorded_at=obs.recorded_at,
            )
        finally:
            db.close()

    # ── Facturación ───────────────────────────────────────────────

    @strawberry.mutation(description="Genera una factura")
    def generate_invoice(self, data: InvoiceInput) -> InvoiceType:
        db = _db()
        try:
            if not data.items:
                raise EmptyServicesError()
            if not db.query(Patient).filter(Patient.id == data.patient_id).first():
                raise PatientNotFoundError()
            total = sum(item.unit_price * item.quantity for item in data.items)
            invoice = Invoice(
                id=uuid.uuid4(),
                patient_id=data.patient_id,
                payment_method=data.payment_method,
                total_amount=total,
            )
            db.add(invoice)
            db.flush()
            for item_data in data.items:
                db.add(InvoiceItem(
                    id=uuid.uuid4(), invoice_id=invoice.id,
                    description=item_data.description,
                    unit_price=item_data.unit_price,
                    quantity=item_data.quantity,
                ))
            db.commit()
            db.refresh(invoice)
            return _invoice_to_type(invoice)
        finally:
            db.close()
