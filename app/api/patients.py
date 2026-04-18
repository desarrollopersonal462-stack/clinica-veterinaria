"""Endpoints REST para la entidad Patient."""

import uuid
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.patient import PatientCreate, PatientUpdate, PatientResponse
from app.services.patient_service import patient_service
from app.exceptions import ValidationError, NotFoundError, OwnerNotFoundError

router = APIRouter(tags=["patients"])


def _error_response(status_code: int, error_type: str, message: str, fields=None):
    body = {"error": {"type": error_type, "message": message}}
    if fields is not None:
        body["error"]["fields"] = fields
    return JSONResponse(status_code=status_code, content=body)


@router.post("/patients", status_code=status.HTTP_201_CREATED, response_model=PatientResponse)
def create_patient(payload: PatientCreate, db: Session = Depends(get_db)):
    try:
        data = payload.model_dump()
        patient = patient_service.register_patient(db, data)
        return patient
    except ValidationError as exc:
        return _error_response(400, "ValidationError", exc.message, exc.fields)
    except OwnerNotFoundError as exc:
        return _error_response(404, "OwnerNotFoundError", exc.message)


@router.put("/patients/{patient_id}", response_model=PatientResponse)
def update_patient(patient_id: uuid.UUID, payload: PatientUpdate, db: Session = Depends(get_db)):
    data = {k: v for k, v in payload.model_dump().items() if v is not None}
    try:
        patient = patient_service.update_patient(db, patient_id, data)
        return patient
    except NotFoundError as exc:
        return _error_response(404, "NotFoundError", exc.message)


@router.get("/owners/{owner_id}/patients", response_model=list[PatientResponse])
def get_patients_by_owner(owner_id: uuid.UUID, db: Session = Depends(get_db)):
    return patient_service.get_patients_by_owner(db, owner_id)
