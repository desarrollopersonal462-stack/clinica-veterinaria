"""Repositorio de acceso a datos para la entidad Appointment."""

import uuid
from datetime import datetime, timezone, date
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from psycopg2.errors import UniqueViolation

from app.models.appointment import Appointment, AppointmentStatus
from app.exceptions import ScheduleConflictError


class AppointmentRepository:

    def create(self, db: Session, data: dict) -> Appointment:
        """Crea una nueva cita. Lanza ScheduleConflictError si hay conflicto de horario."""
        appointment = Appointment(
            id=uuid.uuid4(),
            patient_id=data["patient_id"],
            vet_id=data["vet_id"],
            start_time=data["start_time"],
            reason=data["reason"],
            status=AppointmentStatus.confirmed,
        )
        db.add(appointment)
        try:
            db.flush()
        except IntegrityError as exc:
            db.rollback()
            if exc.orig and isinstance(exc.orig, UniqueViolation):
                raise ScheduleConflictError() from exc
            raise
        return appointment

    def update(self, db: Session, appointment_id: uuid.UUID, data: dict) -> Optional[Appointment]:
        """Actualiza los campos de una cita. Lanza ScheduleConflictError si hay conflicto de horario."""
        appointment = self.get_by_id(db, appointment_id)
        if appointment is None:
            return None

        updatable = {"patient_id", "vet_id", "start_time", "reason"}
        for field, value in data.items():
            if field in updatable:
                setattr(appointment, field, value)

        try:
            db.flush()
        except IntegrityError as exc:
            db.rollback()
            if exc.orig and isinstance(exc.orig, UniqueViolation):
                raise ScheduleConflictError() from exc
            raise
        return appointment

    def cancel(self, db: Session, appointment_id: uuid.UUID) -> Optional[Appointment]:
        """Actualiza el estado de la cita a 'cancelled' y registra cancelled_at."""
        appointment = self.get_by_id(db, appointment_id)
        if appointment is None:
            return None

        appointment.status = AppointmentStatus.cancelled
        appointment.cancelled_at = datetime.now(timezone.utc)
        db.flush()
        return appointment

    def get_by_vet_and_date(self, db: Session, vet_id: uuid.UUID, target_date: date) -> list[Appointment]:
        """Retorna las citas confirmadas de un veterinario en una fecha específica."""
        from sqlalchemy import func, cast
        from sqlalchemy.types import Date

        return (
            db.query(Appointment)
            .filter(
                Appointment.vet_id == vet_id,
                Appointment.status == AppointmentStatus.confirmed,
                cast(Appointment.start_time, Date) == target_date,
            )
            .order_by(Appointment.start_time)
            .all()
        )

    def get_by_id(self, db: Session, appointment_id: uuid.UUID) -> Optional[Appointment]:
        """Retorna la cita con el ID dado, o None si no existe."""
        return db.query(Appointment).filter(Appointment.id == appointment_id).first()

    def get_confirmed_by_vet_and_time(
        self, db: Session, vet_id: uuid.UUID, start_time: datetime
    ) -> Optional[Appointment]:
        """Retorna la cita confirmada de un veterinario en un horario exacto, o None."""
        return (
            db.query(Appointment)
            .filter(
                Appointment.vet_id == vet_id,
                Appointment.start_time == start_time,
                Appointment.status == AppointmentStatus.confirmed,
            )
            .first()
        )


appointment_repository = AppointmentRepository()
