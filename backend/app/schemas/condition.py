from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.condition import ConditionClinicalStatus


class ConditionBase(BaseModel):
    patient_id: UUID
    encounter_id: UUID | None = None
    code: str = Field(min_length=1, max_length=32)
    display_en: str = Field(min_length=1, max_length=512)
    display_uk: str | None = None
    clinical_status: ConditionClinicalStatus = ConditionClinicalStatus.active
    onset_date: date | None = None
    notes: str | None = None


class ConditionCreate(ConditionBase):
    pass


class ConditionUpdate(BaseModel):
    encounter_id: UUID | None = None
    code: str | None = Field(default=None, min_length=1, max_length=32)
    display_en: str | None = Field(default=None, min_length=1, max_length=512)
    display_uk: str | None = None
    clinical_status: ConditionClinicalStatus | None = None
    onset_date: date | None = None
    notes: str | None = None


class ConditionRead(ConditionBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime
