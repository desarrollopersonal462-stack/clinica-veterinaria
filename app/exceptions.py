"""Excepciones de dominio del sistema de gestión de clínica veterinaria."""

from typing import List


class ValidationError(Exception):
    """Campos obligatorios faltantes o con formato inválido."""

    def __init__(self, message: str, fields: List[str] | None = None):
        super().__init__(message)
        self.message = message
        self.fields: List[str] = fields or []


class NotFoundError(Exception):
    """Entidad referenciada no existe."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class DuplicateEmailError(Exception):
    """Correo electrónico ya registrado."""

    def __init__(self, message: str = "El correo electrónico ya está registrado"):
        super().__init__(message)
        self.message = message


class ScheduleConflictError(Exception):
    """Conflicto de horario en la agenda del veterinario."""

    def __init__(self, message: str = "Ya existe una cita en ese horario para el veterinario"):
        super().__init__(message)
        self.message = message


class OwnerNotFoundError(NotFoundError):
    """Propietario no encontrado."""

    def __init__(self, message: str = "El propietario no existe"):
        super().__init__(message)


class PatientNotFoundError(NotFoundError):
    """Paciente no encontrado."""

    def __init__(self, message: str = "El paciente no existe"):
        super().__init__(message)


class EmptyServicesError(Exception):
    """Lista de servicios vacía al generar factura."""

    def __init__(self, message: str = "Se requiere al menos un servicio o tratamiento"):
        super().__init__(message)
        self.message = message
