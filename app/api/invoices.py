"""Endpoints REST para la entidad Invoice."""

import uuid

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.invoice import InvoiceCreate, InvoiceResponse
from app.services.invoice_service import invoice_service
from app.exceptions import ValidationError, PatientNotFoundError, EmptyServicesError, NotFoundError

router = APIRouter(tags=["invoices"])


def _error_response(status_code: int, error_type: str, message: str, fields=None):
    body = {"error": {"type": error_type, "message": message}}
    if fields is not None:
        body["error"]["fields"] = fields
    return JSONResponse(status_code=status_code, content=body)


@router.post("/invoices", status_code=status.HTTP_201_CREATED, response_model=InvoiceResponse)
def create_invoice(payload: InvoiceCreate, db: Session = Depends(get_db)):
    try:
        invoice = invoice_service.generate_invoice(db, payload.model_dump())
        return invoice
    except ValidationError as exc:
        return _error_response(400, "ValidationError", exc.message, exc.fields)
    except PatientNotFoundError as exc:
        return _error_response(404, "PatientNotFoundError", exc.message)
    except EmptyServicesError as exc:
        return _error_response(422, "EmptyServicesError", exc.message)


@router.get("/invoices/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: uuid.UUID, db: Session = Depends(get_db)):
    invoice = invoice_service.get_invoice(db, invoice_id)
    if invoice is None:
        return _error_response(404, "NotFoundError", "Factura no encontrada")
    return invoice
