"""Endpoints REST para la entidad Treatment."""

import uuid

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.treatment import TreatmentCreate, TreatmentResponse, ObservationCreate, ObservationResponse
from app.services.treatment_service import treatment_service
from app.exceptions import ValidationError, NotFoundError

router = APIRouter(tags=["treatments"])


def _error_response(status_code: int, error_type: str, message: str, fields=None):
    body = {"error": {"type": error_type, "message": message}}
    if fields is not None:
        body["error"]["fields"] = fields
    return JSONResponse(status_code=status_code, content=body)


@router.post("/treatments", status_code=status.HTTP_201_CREATED, response_model=TreatmentResponse)
def create_treatment(payload: TreatmentCreate, db: Session = Depends(get_db)):
    try:
        treatment = treatment_service.register_treatment(db, payload.model_dump())
        return treatment
    except ValidationError as exc:
        return _error_response(400, "ValidationError", exc.message, exc.fields)


@router.get(
    "/patients/{patient_id}/treatments/active",
    response_model=list[TreatmentResponse],
)
def get_active_treatments(patient_id: uuid.UUID, db: Session = Depends(get_db)):
    return treatment_service.get_active_treatments(db, patient_id)


@router.post(
    "/treatments/{treatment_id}/observations",
    status_code=status.HTTP_201_CREATED,
    response_model=ObservationResponse,
)
def add_observation(
    treatment_id: uuid.UUID, payload: ObservationCreate, db: Session = Depends(get_db)
):
    try:
        observation = treatment_service.add_observation(db, treatment_id, payload.text)
        return observation
    except NotFoundError as exc:
        return _error_response(404, "NotFoundError", exc.message)
