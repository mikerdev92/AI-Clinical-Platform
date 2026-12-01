from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.encounter import EncounterClass, EncounterStatus


class EncounterBase(BaseModel):
    patient_id: UUID
    attending_doctor_id: UUID | None = None
    status: EncounterStatus = EncounterStatus.finished
    encounter_class: EncounterClass = EncounterClass.ambulatory
    reason_en: str | None = Field(default=None, max_length=512)
    reason_uk: str | None = Field(default=None, max_length=512)
    started_at: datetime
    ended_at: datetime | None = None
    location: str | None = None
    summary: str | None = None


class EncounterCreate(EncounterBase):
    pass


class EncounterUpdate(BaseModel):
    attending_doctor_id: UUID | None = None
    status: EncounterStatus | None = None
    encounter_class: EncounterClass | None = None
    reason_en: str | None = None
    reason_uk: str | None = None
    started_at: datetime | None = None
    ended_at: datetime | None = None
    location: str | None = None
    summary: str | None = None


class EncounterRead(EncounterBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime
