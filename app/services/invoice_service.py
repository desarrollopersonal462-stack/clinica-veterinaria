"""Servicio de lógica de negocio para la entidad Invoice."""

import uuid

from sqlalchemy.orm import Session

from app.models.invoice import Invoice
from app.repositories.invoice_repository import invoice_repository
from app.repositories.patient_repository import patient_repository
from app.exceptions import EmptyServicesError, PatientNotFoundError


class InvoiceService:

    def generate_invoice(self, db: Session, data: dict) -> Invoice:
        """
        Genera una factura para un paciente.

        Lanza:
            EmptyServicesError: si la lista de ítems está vacía.
            PatientNotFoundError: si el paciente no existe.
        """
        if not data.get("items"):
            raise EmptyServicesError()

        patient = patient_repository.get_by_id(db, data["patient_id"])
        if patient is None:
            raise PatientNotFoundError()

        invoice = invoice_repository.create(db, data)
        db.commit()
        db.refresh(invoice)
        return invoice

    def get_invoice(self, db: Session, invoice_id: uuid.UUID) -> Invoice | None:
        """Retorna la factura con el ID dado, o None si no existe."""
        return invoice_repository.get_by_id(db, invoice_id)


invoice_service = InvoiceService()
