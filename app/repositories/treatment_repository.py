"""Repositorio de acceso a datos para las entidades Treatment y TreatmentObservation."""

import uuid
from datetime import date, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app.models.treatment import Treatment, TreatmentObservation, TreatmentStatus


class TreatmentRepository:

    def create(self, db: Session, data: dict) -> Treatment:
        """Crea un nuevo tratamiento."""
        treatment = Treatment(
            id=uuid.uuid4(),
            patient_id=data["patient_id"],
            name=data["name"],
            dose=data["dose"],
            start_date=data["start_date"],
            duration_days=data["duration_days"],
            status=TreatmentStatus.active,
        )
        db.add(treatment)
        db.flush()
        return treatment

    def get_active_by_patient(self, db: Session, patient_id: uuid.UUID) -> list[Treatment]:
        """
        Retorna los tratamientos activos de un paciente cuya fecha de finalización
        (start_date + duration_days) sea posterior a la fecha actual.
        """
        from datetime import timedelta
        today = date.today()
        candidates = (
            db.query(Treatment)
            .filter(
                Treatment.patient_id == patient_id,
                Treatment.status == TreatmentStatus.active,
            )
            .all()
        )
        return [t for t in candidates if t.start_date + timedelta(days=t.duration_days) > today]

    def add_observation(
        self, db: Session, treatment_id: uuid.UUID, text: str
    ) -> Optional[TreatmentObservation]:
        """Agrega una observación a un tratamiento. Retorna None si el tratamiento no existe."""
        treatment = self.get_by_id(db, treatment_id)
        if treatment is None:
            return None
        observation = TreatmentObservation(
            id=uuid.uuid4(),
            treatment_id=treatment_id,
            text=text,
        )
        db.add(observation)
        db.flush()
        return observation

    def expire_treatments(self, db: Session) -> int:
        """
        Actualiza a 'finished' los tratamientos activos cuya fecha de finalización
        (start_date + duration_days días) sea <= fecha actual.
        Retorna el número de tratamientos expirados.
        """
        today = date.today()
        treatments = (
            db.query(Treatment)
            .filter(Treatment.status == TreatmentStatus.active)
            .all()
        )
        expired = 0
        for t in treatments:
            end_date = t.start_date + timedelta(days=t.duration_days)
            if end_date <= today:
                t.status = TreatmentStatus.finished
                expired += 1
        if expired:
            db.flush()
        return expired

    def get_by_id(self, db: Session, treatment_id: uuid.UUID) -> Optional[Treatment]:
        """Retorna el tratamiento con el ID dado, o None si no existe."""
        return db.query(Treatment).filter(Treatment.id == treatment_id).first()


treatment_repository = TreatmentRepository()
