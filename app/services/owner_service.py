"""Servicio de lógica de negocio para la entidad Owner."""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from app.models.owner import Owner
from app.repositories.owner_repository import owner_repository
from app.exceptions import ValidationError, NotFoundError


REQUIRED_FIELDS = ["full_name", "phone", "email", "address"]


class OwnerService:

    def register_owner(self, db: Session, data: dict) -> Owner:
        """
        Registra un nuevo propietario.

        Lanza:
            ValidationError: si algún campo obligatorio está ausente o vacío.
            DuplicateEmailError: si el correo ya está registrado (propagado desde el repositorio).
        """
        missing = [f for f in REQUIRED_FIELDS if not data.get(f)]
        if missing:
            raise ValidationError(
                message="Campos obligatorios faltantes",
                fields=missing,
            )
        owner = owner_repository.create(db, data)
        db.commit()
        db.refresh(owner)
        return owner

    def update_owner(self, db: Session, owner_id: uuid.UUID, data: dict) -> Owner:
        """
        Actualiza los datos de un propietario existente.

        Lanza:
            NotFoundError: si el propietario no existe.
            DuplicateEmailError: si el nuevo correo ya está en uso (propagado desde el repositorio).
        """
        owner = owner_repository.update(db, owner_id, data)
        if owner is None:
            raise NotFoundError(f"Propietario con id '{owner_id}' no encontrado")
        db.commit()
        db.refresh(owner)
        return owner

    def get_owner(self, db: Session, owner_id: uuid.UUID) -> Owner:
        """
        Retorna un propietario por su ID.

        Lanza:
            NotFoundError: si el propietario no existe.
        """
        owner = owner_repository.get_by_id(db, owner_id)
        if owner is None:
            raise NotFoundError(f"Propietario con id '{owner_id}' no encontrado")
        return owner


owner_service = OwnerService()
