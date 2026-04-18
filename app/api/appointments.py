"""Endpoints REST para la entidad Appointment."""

import uuid
from datetime import date
from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.appointment import AppointmentCreate, AppointmentUpdate, AppointmentResponse
from app.services.appointment_service import appointment_service
from app.exceptions import ValidationError, NotFoundError, ScheduleConflictError

router = APIRouter(tags=["appointments"])


def _error_response(status_code: int, error_type: str, message: str, fields=None):
    body = {"error": {"type": error_type, "message": message}}
    if fields is not None:
        body["error"]["fields"] = fields
    return JSONResponse(status_code=status_code, content=body)


@router.post("/appointments", status_code=status.HTTP_201_CREATED, response_model=AppointmentResponse)
def create_appointment(payload: AppointmentCreate, db: Session = Depends(get_db)):
    try:
        appointment = appointment_service.schedule_appointment(db, payload.model_dump())
        return appointment
    except ValidationError as exc:
        return _error_response(400, "ValidationError", exc.message, exc.fields)
    except ScheduleConflictError as exc:
        return _error_response(409, "ScheduleConflictError", exc.message)


@router.put("/appointments/{appointment_id}", response_model=AppointmentResponse)
def update_appointment(
    appointment_id: uuid.UUID, payload: AppointmentUpdate, db: Session = Depends(get_db)
):
    data = {k: v for k, v in payload.model_dump().items() if v is not None}
    try:
        appointment = appointment_service.modify_appointment(db, appointment_id, data)
        return appointment
    except ValidationError as exc:
        return _error_response(400, "ValidationError", exc.message, exc.fields)
    except NotFoundError as exc:
        return _error_response(404, "NotFoundError", exc.message)
    except ScheduleConflictError as exc:
        return _error_response(409, "ScheduleConflictError", exc.message)


@router.delete("/appointments/{appointment_id}", response_model=AppointmentResponse)
def cancel_appointment(appointment_id: uuid.UUID, db: Session = Depends(get_db)):
    try:
        appointment = appointment_service.cancel_appointment(db, appointment_id)
        return appointment
    except NotFoundError as exc:
        return _error_response(404, "NotFoundError", exc.message)


@router.get("/vets/{vet_id}/agenda", response_model=list[AppointmentResponse])
def get_agenda(
    vet_id: uuid.UUID,
    date: date = Query(..., description="Fecha en formato YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    return appointment_service.get_agenda(db, vet_id, date)
