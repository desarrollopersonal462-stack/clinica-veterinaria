"""Schemas Pydantic para la entidad Owner."""

import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr


class OwnerCreate(BaseModel):
    full_name: str
    phone: str
    email: EmailStr
    address: str


class OwnerUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    address: str | None = None


class OwnerResponse(BaseModel):
    id: uuid.UUID
    full_name: str
    phone: str
    email: str
    address: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
