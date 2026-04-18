import uuid
from datetime import date, datetime, timezone
from sqlalchemy import String, Date, DateTime, Integer, Text, ForeignKey, CheckConstraint, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import enum


class TreatmentStatus(str, enum.Enum):
    active = "active"
    finished = "finished"


class Treatment(Base):
    __tablename__ = "treatments"
    __table_args__ = (
        CheckConstraint("duration_days > 0", name="ck_treatment_duration_positive"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    dose: Mapped[str] = mapped_column(String(255), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    duration_days: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[TreatmentStatus] = mapped_column(
        SAEnum(TreatmentStatus, name="treatment_status", create_type=False),
        nullable=False,
        default=TreatmentStatus.active,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    patient: Mapped["Patient"] = relationship("Patient", back_populates="treatments")
    observations: Mapped[list["TreatmentObservation"]] = relationship(
        "TreatmentObservation", back_populates="treatment"
    )


class TreatmentObservation(Base):
    __tablename__ = "treatment_observations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    treatment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("treatments.id"), nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    treatment: Mapped["Treatment"] = relationship("Treatment", back_populates="observations")
