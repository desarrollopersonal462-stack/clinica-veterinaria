"""Endpoints REST para la entidad Owner."""

import uuid
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.owner import OwnerCreate, OwnerUpdate, OwnerResponse
from app.services.owner_service import owner_service
from app.exceptions import ValidationError, NotFoundError, DuplicateEmailError

router = APIRouter(prefix="/owners", tags=["owners"])


def _error_response(status_code: int, error_type: str, message: str, fields=None):
    body = {"error": {"type": error_type, "message": message}}
    if fields is not None:
        body["error"]["fields"] = fields
    return JSONResponse(status_code=status_code, content=body)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=OwnerResponse)
def create_owner(payload: OwnerCreate, db: Session = Depends(get_db)):
    try:
        owner = owner_service.register_owner(db, payload.model_dump())
        return owner
    except ValidationError as exc:
        return _error_response(400, "ValidationError", exc.message, exc.fields)
    except DuplicateEmailError as exc:
        return _error_response(409, "DuplicateEmailError", exc.message)


@router.put("/{owner_id}", response_model=OwnerResponse)
def update_owner(owner_id: uuid.UUID, payload: OwnerUpdate, db: Session = Depends(get_db)):
    data = {k: v for k, v in payload.model_dump().items() if v is not None}
    try:
        owner = owner_service.update_owner(db, owner_id, data)
        return owner
    except NotFoundError as exc:
        return _error_response(404, "NotFoundError", exc.message)
    except DuplicateEmailError as exc:
        return _error_response(409, "DuplicateEmailError", exc.message)


@router.get("/{owner_id}", response_model=OwnerResponse)
def get_owner(owner_id: uuid.UUID, db: Session = Depends(get_db)):
    try:
        owner = owner_service.get_owner(db, owner_id)
        return owner
    except NotFoundError as exc:
        return _error_response(404, "NotFoundError", exc.message)
