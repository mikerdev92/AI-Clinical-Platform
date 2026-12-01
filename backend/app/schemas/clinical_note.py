from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.clinical_note import ClinicalNoteType


class ClinicalNoteBase(BaseModel):
    patient_id: UUID
    encounter_id: UUID | None = None
    note_type: ClinicalNoteType = ClinicalNoteType.progress
    title: str = Field(min_length=1, max_length=255)
    title_uk: str | None = None
    body: str = Field(min_length=1)
    body_uk: str | None = None


class ClinicalNoteCreate(ClinicalNoteBase):
    pass


class ClinicalNoteUpdate(BaseModel):
    encounter_id: UUID | None = None
    note_type: ClinicalNoteType | None = None
    title: str | None = Field(default=None, min_length=1, max_length=255)
    title_uk: str | None = None
    body: str | None = Field(default=None, min_length=1)
    body_uk: str | None = None


class ClinicalNoteRead(ClinicalNoteBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    author_id: UUID | None = None
    created_at: datetime
    updated_at: datetime
