"""Repositorio de acceso a datos para las entidades Invoice e InvoiceItem."""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from app.models.invoice import Invoice, InvoiceItem


class InvoiceRepository:

    def create(self, db: Session, data: dict) -> Invoice:
        """
        Crea una factura con sus ítems.
        El invoice_number es asignado automáticamente por PostgreSQL (BIGSERIAL).
        Calcula total_amount = sum(unit_price * quantity) de cada ítem.
        """
        items_data = data["items"]
        total_amount = sum(item["unit_price"] * item["quantity"] for item in items_data)

        invoice = Invoice(
            id=uuid.uuid4(),
            patient_id=data["patient_id"],
            payment_method=data["payment_method"],
            total_amount=total_amount,
        )
        db.add(invoice)
        db.flush()  # obtiene el id para los ítems

        for item_data in items_data:
            item = InvoiceItem(
                id=uuid.uuid4(),
                invoice_id=invoice.id,
                description=item_data["description"],
                unit_price=item_data["unit_price"],
                quantity=item_data["quantity"],
            )
            db.add(item)

        db.flush()
        return invoice

    def get_by_id(self, db: Session, invoice_id: uuid.UUID) -> Optional[Invoice]:
        """Retorna la factura con el ID dado, o None si no existe."""
        return db.query(Invoice).filter(Invoice.id == invoice_id).first()


invoice_repository = InvoiceRepository()
