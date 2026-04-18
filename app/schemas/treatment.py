"""Schemas Pydantic para las entidades Treatment y TreatmentObservation."""

import uuid
from datetime import date, datetime

from pydantic import BaseModel

from app.models.treatment import TreatmentStatus


class TreatmentCreate(BaseModel):
    patient_id: uuid.UUID
    name: str
    dose: str
    start_date: date
    duration_days: int


class ObservationCreate(BaseModel):
    text: str


class ObservationResponse(BaseModel):
    id: uuid.UUID
    treatment_id: uuid.UUID
    text: str
    recorded_at: datetime

    model_config = {"from_attributes": True}


class TreatmentResponse(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    name: str
    dose: str
    start_date: date
    duration_days: int
    status: TreatmentStatus
    created_at: datetime

    model_config = {"from_attributes": True}
