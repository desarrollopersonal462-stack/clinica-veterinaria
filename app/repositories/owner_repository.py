"""Repositorio de acceso a datos para la entidad Owner."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from psycopg2.errors import UniqueViolation

from app.models.owner import Owner
from app.exceptions import DuplicateEmailError


class OwnerRepository:

    def create(self, db: Session, data: dict) -> Owner:
        """Crea un nuevo propietario. Lanza DuplicateEmailError si el correo ya existe."""
        owner = Owner(
            id=uuid.uuid4(),
            full_name=data["full_name"],
            phone=data["phone"],
            email=data["email"],
            address=data["address"],
        )
        db.add(owner)
        try:
            db.flush()
        except IntegrityError as exc:
            db.rollback()
            if exc.orig and isinstance(exc.orig, UniqueViolation):
                raise DuplicateEmailError() from exc
            raise
        return owner

    def update(self, db: Session, owner_id: uuid.UUID, data: dict) -> Owner:
        """Actualiza los campos proporcionados de un propietario existente."""
        owner = self.get_by_id(db, owner_id)
        if owner is None:
            return None  # el servicio se encarga de lanzar NotFoundError

        updatable = {"full_name", "phone", "email", "address"}
        for field, value in data.items():
            if field in updatable:
                setattr(owner, field, value)
        owner.updated_at = datetime.now(timezone.utc)

        try:
            db.flush()
        except IntegrityError as exc:
            db.rollback()
            if exc.orig and isinstance(exc.orig, UniqueViolation):
                raise DuplicateEmailError() from exc
            raise
        return owner

    def get_by_id(self, db: Session, owner_id: uuid.UUID) -> Optional[Owner]:
        """Retorna el propietario con el ID dado, o None si no existe."""
        return db.query(Owner).filter(Owner.id == owner_id).first()

    def get_by_email(self, db: Session, email: str) -> Optional[Owner]:
        """Retorna el propietario con el correo dado, o None si no existe."""
        return db.query(Owner).filter(Owner.email == email).first()


owner_repository = OwnerRepository()
