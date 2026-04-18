"""Servicio de notificaciones para recordatorios de citas."""

import logging
import os
import smtplib
from datetime import datetime, timedelta, timezone
from email.mime.text import MIMEText

from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.models.appointment import Appointment, AppointmentStatus

logger = logging.getLogger(__name__)


def _send_email(to_email: str, subject: str, body: str) -> None:
    """Envía un correo electrónico o simula el envío si no hay configuración SMTP."""
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = os.getenv("SMTP_PORT")
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_from = os.getenv("SMTP_FROM", smtp_user)

    if smtp_host and smtp_port and smtp_user and smtp_password:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = smtp_from
        msg["To"] = to_email

        with smtplib.SMTP(smtp_host, int(smtp_port)) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.sendmail(smtp_from, [to_email], msg.as_string())

        logger.info("Correo enviado a %s — Asunto: %s", to_email, subject)
    else:
        logger.info(
            "[SIMULADO] Recordatorio de cita → Para: %s | Asunto: %s | Cuerpo: %s",
            to_email,
            subject,
            body,
        )


def send_appointment_reminders(db: Session) -> None:
    """Consulta citas confirmadas en las próximas 24 horas y envía recordatorios."""
    now = datetime.now(timezone.utc)
    window_end = now + timedelta(hours=24)

    appointments = (
        db.query(Appointment)
        .filter(
            and_(
                Appointment.status == AppointmentStatus.confirmed,
                Appointment.start_time > now,
                Appointment.start_time <= window_end,
                Appointment.reminder_sent == False,  # noqa: E712
            )
        )
        .all()
    )

    logger.info("Recordatorios pendientes encontrados: %d", len(appointments))

    for appointment in appointments:
        try:
            patient = appointment.patient
            owner = patient.owner if patient else None

            if owner is None:
                logger.warning(
                    "Cita %s sin propietario asociado, omitiendo recordatorio.",
                    appointment.id,
                )
                continue

            subject = f"Recordatorio de cita para {patient.name}"
            body = (
                f"Estimado/a {owner.full_name},\n\n"
                f"Le recordamos que su mascota {patient.name} tiene una cita programada "
                f"para el {appointment.start_time.strftime('%d/%m/%Y a las %H:%M')} UTC.\n\n"
                f"Motivo: {appointment.reason}\n\n"
                "Por favor, confirme su asistencia o contáctenos si necesita reprogramar.\n\n"
                "Clínica Veterinaria"
            )

            _send_email(owner.email, subject, body)

            appointment.reminder_sent = True
            db.commit()

            logger.info(
                "Recordatorio enviado para cita %s (paciente: %s, propietario: %s)",
                appointment.id,
                patient.name,
                owner.email,
            )

        except Exception as exc:  # pylint: disable=broad-except
            logger.error(
                "Error al enviar recordatorio para cita %s: %s",
                appointment.id,
                exc,
                exc_info=True,
            )
            db.rollback()
