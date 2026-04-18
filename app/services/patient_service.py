"""Servicio de lógica de negocio para la entidad Patient."""

import uuid

from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.repositories.patient_repository import patient_repository
from app.exceptions import ValidationError, NotFoundError


REQUIRED_FIELDS = ["name", "species", "breed", "birth_date", "owner_id"]


class PatientService:

    def register_patient(self, db: Session, data: dict) -> Patient:
        """
        Registra un nuevo paciente.

        Lanza:
            ValidationError: si algún campo obligatorio está ausente o vacío.
            OwnerNotFoundError: si el propietario referenciado no existe (propagado desde el repositorio).
        """
        missing = [f for f in REQUIRED_FIELDS if not data.get(f)]
        if missing:
            raise ValidationError(
                message="Campos obligatorios faltantes",
                fields=missing,
            )
        patient = patient_repository.create(db, data)
        db.commit()
        db.refresh(patient)
        return patient

    def update_patient(self, db: Session, patient_id: uuid.UUID, data: dict) -> Patient:
        """
        Actualiza los datos de un paciente existente.

        Lanza:
            NotFoundError: si el paciente no existe.
        """
        patient = patient_repository.update(db, patient_id, data)
        if patient is None:
            raise NotFoundError(f"Paciente con id '{patient_id}' no encontrado")
        db.commit()
        db.refresh(patient)
        return patient

    def get_patients_by_owner(self, db: Session, owner_id: uuid.UUID) -> list[Patient]:
        """Retorna todos los pacientes asociados a un propietario."""
        return patient_repository.get_by_owner(db, owner_id)


patient_service = PatientService()
