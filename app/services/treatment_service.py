"""Servicio de lógica de negocio para la entidad Treatment."""

import uuid

from sqlalchemy.orm import Session

from app.models.treatment import Treatment, TreatmentObservation
from app.repositories.treatment_repository import treatment_repository
from app.exceptions import ValidationError, NotFoundError


REQUIRED_FIELDS = ["patient_id", "name", "dose", "start_date", "duration_days"]


class TreatmentService:

    def register_treatment(self, db: Session, data: dict) -> Treatment:
        """
        Registra un nuevo tratamiento.

        Lanza:
            ValidationError: si algún campo obligatorio está ausente o duration_days <= 0.
        """
        missing = [f for f in REQUIRED_FIELDS if data.get(f) is None]
        if missing:
            raise ValidationError(
                message="Campos obligatorios faltantes",
                fields=missing,
            )

        if data["duration_days"] <= 0:
            raise ValidationError(
                message="La duración del tratamiento debe ser mayor a cero",
                fields=["duration_days"],
            )

        treatment = treatment_repository.create(db, data)
        db.commit()
        db.refresh(treatment)
        return treatment

    def get_active_treatments(self, db: Session, patient_id: uuid.UUID) -> list[Treatment]:
        """Retorna los tratamientos activos de un paciente."""
        return treatment_repository.get_active_by_patient(db, patient_id)

    def add_observation(
        self, db: Session, treatment_id: uuid.UUID, text: str
    ) -> TreatmentObservation:
        """
        Agrega una observación a un tratamiento existente.

        Lanza:
            NotFoundError: si el tratamiento no existe.
        """
        observation = treatment_repository.add_observation(db, treatment_id, text)
        if observation is None:
            raise NotFoundError(f"Tratamiento con id '{treatment_id}' no encontrado")
        db.commit()
        db.refresh(observation)
        return observation


treatment_service = TreatmentService()
