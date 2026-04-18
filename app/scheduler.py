"""Scheduler de tareas periódicas con APScheduler."""

import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.database import SessionLocal
from app.services.notification_service import send_appointment_reminders
from app.repositories.treatment_repository import treatment_repository

logger = logging.getLogger(__name__)

_scheduler = BackgroundScheduler()


def _run_reminders() -> None:
    """Wrapper que crea una sesión de BD y ejecuta el envío de recordatorios."""
    db = SessionLocal()
    try:
        send_appointment_reminders(db)
    finally:
        db.close()


def _run_expire_treatments() -> None:
    """Wrapper que crea una sesión de BD y expira los tratamientos vencidos."""
    db = SessionLocal()
    try:
        expired = treatment_repository.expire_treatments(db)
        db.commit()
        if expired:
            logger.info("Tratamientos expirados: %d", expired)
    except Exception:
        db.rollback()
        logger.exception("Error al expirar tratamientos")
    finally:
        db.close()


def start_scheduler() -> None:
    """Inicia el scheduler y registra los jobs periódicos (cada hora)."""
    _scheduler.add_job(_run_reminders, "interval", hours=1, id="appointment_reminders")
    _scheduler.add_job(_run_expire_treatments, "interval", hours=1, id="expire_treatments")
    _scheduler.start()
    logger.info("Scheduler iniciado — recordatorios y expiración de tratamientos cada hora.")


def stop_scheduler() -> None:
    """Detiene el scheduler de forma ordenada."""
    if _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Scheduler detenido.")
