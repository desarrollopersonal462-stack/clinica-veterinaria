"""Schemas Pydantic para la entidad Appointment."""

import uuid
from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel

from app.models.appointment import AppointmentStatus


class AppointmentCreate(BaseModel):
    patient_id: uuid.UUID
    vet_id: uuid.UUID
    start_time: datetime
    reason: str


class AppointmentUpdate(BaseModel):
    patient_id: Optional[uuid.UUID] = None
    vet_id: Optional[uuid.UUID] = None
    start_time: Optional[datetime] = None
    reason: Optional[str] = None


class AppointmentResponse(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    vet_id: uuid.UUID
    start_time: datetime
    reason: str
    status: AppointmentStatus
    cancelled_at: Optional[datetime] = None
    reminder_sent: bool
    created_at: datetime

    model_config = {"from_attributes": True}
