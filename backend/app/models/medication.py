import enum
import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Medication(Base):
    """Medication catalog entry (FHIR Medication-inspired)."""

    __tablename__ = "medications"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code: Mapped[str | None] = mapped_column(String(64), index=True)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    name_uk: Mapped[str | None] = mapped_column(String(255))
    form: Mapped[str | None] = mapped_column(String(128))
    strength: Mapped[str | None] = mapped_column(String(128))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    prescriptions = relationship("Prescription", back_populates="medication")


class PrescriptionStatus(str, enum.Enum):
    active = "active"
    completed = "completed"
    stopped = "stopped"
    draft = "draft"


class Prescription(Base):
    """FHIR MedicationRequest-inspired prescription."""

    __tablename__ = "prescriptions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False
    )
    encounter_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("encounters.id", ondelete="SET NULL"), index=True
    )
    medication_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("medications.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    status: Mapped[PrescriptionStatus] = mapped_column(
        Enum(PrescriptionStatus, name="prescription_status"),
        default=PrescriptionStatus.active,
        nullable=False,
    )
    dosage_instruction: Mapped[str | None] = mapped_column(String(512))
    dosage_instruction_uk: Mapped[str | None] = mapped_column(String(512))
    authored_on: Mapped[date] = mapped_column(Date, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    patient = relationship("Patient", back_populates="prescriptions")
    encounter = relationship("Encounter", back_populates="prescriptions")
    medication = relationship("Medication", back_populates="prescriptions")
