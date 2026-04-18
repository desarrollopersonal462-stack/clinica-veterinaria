"""Schemas Pydantic para la entidad Patient."""

import uuid
from datetime import date, datetime
from pydantic import BaseModel


class PatientCreate(BaseModel):
    name: str
    species: str
    breed: str
    birth_date: date
    owner_id: uuid.UUID


class PatientUpdate(BaseModel):
    name: str | None = None
    species: str | None = None
    breed: str | None = None
    birth_date: date | None = None


class PatientResponse(BaseModel):
    id: uuid.UUID
    owner_id: uuid.UUID
    name: str
    species: str
    breed: str
    birth_date: date
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
