"""Repositorio de acceso a datos para la entidad Patient."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from psycopg2.errors import ForeignKeyViolation

from app.models.patient import Patient
from app.exceptions import OwnerNotFoundError


class PatientRepository:

    def create(self, db: Session, data: dict) -> Patient:
        """Crea un nuevo paciente. Lanza OwnerNotFoundError si el propietario no existe."""
        patient = Patient(
            id=uuid.uuid4(),
            owner_id=data["owner_id"],
            name=data["name"],
            species=data["species"],
            breed=data["breed"],
            birth_date=data["birth_date"],
        )
        db.add(patient)
        try:
            db.flush()
        except IntegrityError as exc:
            db.rollback()
            if exc.orig and isinstance(exc.orig, ForeignKeyViolation):
                raise OwnerNotFoundError() from exc
            raise
        return patient

    def update(self, db: Session, patient_id: uuid.UUID, data: dict) -> Optional[Patient]:
        """Actualiza los campos proporcionados de un paciente existente."""
        patient = self.get_by_id(db, patient_id)
        if patient is None:
            return None

        updatable = {"name", "species", "breed", "birth_date"}
        for field, value in data.items():
            if field in updatable:
                setattr(patient, field, value)
        patient.updated_at = datetime.now(timezone.utc)

        db.flush()
        return patient

    def get_by_id(self, db: Session, patient_id: uuid.UUID) -> Optional[Patient]:
        """Retorna el paciente con el ID dado, o None si no existe."""
        return db.query(Patient).filter(Patient.id == patient_id).first()

    def get_by_owner(self, db: Session, owner_id: uuid.UUID) -> list[Patient]:
        """Retorna todos los pacientes asociados a un propietario."""
        return db.query(Patient).filter(Patient.owner_id == owner_id).all()


patient_repository = PatientRepository()
