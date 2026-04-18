"""Servicio de lógica de negocio para la entidad Appointment."""

import uuid
from datetime import date

from sqlalchemy.orm import Session

from app.models.appointment import Appointment, AppointmentStatus
from app.repositories.appointment_repository import appointment_repository
from app.exceptions import ValidationError, NotFoundError, ScheduleConflictError


REQUIRED_FIELDS = ["patient_id", "vet_id", "start_time", "reason"]


class AppointmentService:

    def schedule_appointment(self, db: Session, data: dict) -> Appointment:
        """
        Programa una nueva cita.

        Lanza:
            ValidationError: si algún campo obligatorio está ausente.
            ScheduleConflictError: si el veterinario ya tiene una cita confirmada en ese horario.
        """
        missing = [f for f in REQUIRED_FIELDS if not data.get(f)]
        if missing:
            raise ValidationError(
                message="Campos obligatorios faltantes",
                fields=missing,
            )

        # Primera línea de defensa: validar en capa de servicio
        conflict = appointment_repository.get_confirmed_by_vet_and_time(
            db, data["vet_id"], data["start_time"]
        )
        if conflict:
            raise ScheduleConflictError()

        appointment = appointment_repository.create(db, data)
        db.commit()
        db.refresh(appointment)
        return appointment

    def modify_appointment(self, db: Session, appointment_id: uuid.UUID, data: dict) -> Appointment:
        """
        Modifica una cita existente.

        Lanza:
            NotFoundError: si la cita no existe.
            ScheduleConflictError: si el nuevo horario genera conflicto con otra cita del veterinario.
        """
        existing = appointment_repository.get_by_id(db, appointment_id)
        if existing is None:
            raise NotFoundError(f"Cita con id '{appointment_id}' no encontrada")

        # Determinar vet_id y start_time resultantes para validar conflicto
        new_vet_id = data.get("vet_id", existing.vet_id)
        new_start_time = data.get("start_time", existing.start_time)

        # Solo validar conflicto si cambia el horario o el veterinario
        if new_vet_id != existing.vet_id or new_start_time != existing.start_time:
            conflict = appointment_repository.get_confirmed_by_vet_and_time(
                db, new_vet_id, new_start_time
            )
            if conflict and conflict.id != appointment_id:
                raise ScheduleConflictError()

        appointment = appointment_repository.update(db, appointment_id, data)
        db.commit()
        db.refresh(appointment)
        return appointment

    def cancel_appointment(self, db: Session, appointment_id: uuid.UUID) -> Appointment:
        """
        Cancela una cita. Idempotente: si ya está cancelada, retorna el estado actual sin error.

        Lanza:
            NotFoundError: si la cita no existe.
        """
        appointment = appointment_repository.get_by_id(db, appointment_id)
        if appointment is None:
            raise NotFoundError(f"Cita con id '{appointment_id}' no encontrada")

        # Idempotencia: si ya está cancelada, retornar sin modificar
        if appointment.status == AppointmentStatus.cancelled:
            return appointment

        appointment = appointment_repository.cancel(db, appointment_id)
        db.commit()
        db.refresh(appointment)
        return appointment

    def get_agenda(self, db: Session, vet_id: uuid.UUID, target_date: date) -> list[Appointment]:
        """Retorna las citas confirmadas de un veterinario en una fecha específica."""
        return appointment_repository.get_by_vet_and_date(db, vet_id, target_date)


appointment_service = AppointmentService()
