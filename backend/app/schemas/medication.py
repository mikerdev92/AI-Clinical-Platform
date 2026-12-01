from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.medication import PrescriptionStatus


class MedicationBase(BaseModel):
    code: str | None = None
    name_en: str = Field(min_length=1, max_length=255)
    name_uk: str | None = None
    form: str | None = None
    strength: str | None = None


class MedicationCreate(MedicationBase):
    pass


class MedicationRead(MedicationBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class PrescriptionBase(BaseModel):
    patient_id: UUID
    encounter_id: UUID | None = None
    medication_id: UUID
    status: PrescriptionStatus = PrescriptionStatus.active
    dosage_instruction: str | None = None
    dosage_instruction_uk: str | None = None
    authored_on: date
    notes: str | None = None


class PrescriptionCreate(PrescriptionBase):
    pass


class PrescriptionUpdate(BaseModel):
    encounter_id: UUID | None = None
    medication_id: UUID | None = None
    status: PrescriptionStatus | None = None
    dosage_instruction: str | None = None
    dosage_instruction_uk: str | None = None
    authored_on: date | None = None
    notes: str | None = None


class PrescriptionRead(PrescriptionBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime
    medication: MedicationRead | None = None
