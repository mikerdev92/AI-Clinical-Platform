import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class EncounterStatus(str, enum.Enum):
    planned = "planned"
    in_progress = "in_progress"
    finished = "finished"
    cancelled = "cancelled"


class EncounterClass(str, enum.Enum):
    ambulatory = "ambulatory"
    emergency = "emergency"
    inpatient = "inpatient"
    virtual = "virtual"


class Encounter(Base):
    """FHIR-inspired Encounter (visit) resource."""

    __tablename__ = "encounters"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False
    )
    attending_doctor_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    status: Mapped[EncounterStatus] = mapped_column(
        Enum(EncounterStatus, name="encounter_status"), default=EncounterStatus.finished, nullable=False
    )
    encounter_class: Mapped[EncounterClass] = mapped_column(
        Enum(EncounterClass, name="encounter_class"),
        default=EncounterClass.ambulatory,
        nullable=False,
    )
    reason_en: Mapped[str | None] = mapped_column(String(512))
    reason_uk: Mapped[str | None] = mapped_column(String(512))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    location: Mapped[str | None] = mapped_column(String(255))
    summary: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    patient = relationship("Patient", back_populates="encounters")
    attending_doctor = relationship("User", back_populates="encounters")
    conditions = relationship("Condition", back_populates="encounter")
    clinical_notes = relationship("ClinicalNote", back_populates="encounter")
    prescriptions = relationship("Prescription", back_populates="encounter")
