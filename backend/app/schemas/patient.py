from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.patient import AdministrativeGender
from app.schemas.clinical_note import ClinicalNoteRead
from app.schemas.condition import ConditionRead
from app.schemas.encounter import EncounterRead
from app.schemas.medication import PrescriptionRead


class PatientBase(BaseModel):
    mrn: str = Field(min_length=1, max_length=64)
    given_name: str = Field(min_length=1, max_length=128)
    family_name: str = Field(min_length=1, max_length=128)
    given_name_uk: str | None = None
    family_name_uk: str | None = None
    birth_date: date
    gender: AdministrativeGender
    phone: str | None = None
    email: EmailStr | None = None
    address_line: str | None = None
    city: str | None = None
    region: str | None = None
    postal_code: str | None = None
    country: str = Field(default="UA", min_length=2, max_length=2)
    notes: str | None = None
    notes_uk: str | None = None


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    mrn: str | None = Field(default=None, min_length=1, max_length=64)
    given_name: str | None = Field(default=None, min_length=1, max_length=128)
    family_name: str | None = Field(default=None, min_length=1, max_length=128)
    given_name_uk: str | None = None
    family_name_uk: str | None = None
    birth_date: date | None = None
    gender: AdministrativeGender | None = None
    phone: str | None = None
    email: EmailStr | None = None
    address_line: str | None = None
    city: str | None = None
    region: str | None = None
    postal_code: str | None = None
    country: str | None = Field(default=None, min_length=2, max_length=2)
    notes: str | None = None
    notes_uk: str | None = None


class PatientRead(PatientBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class PatientHistory(BaseModel):
    patient: PatientRead
    encounters: list[EncounterRead]
    conditions: list[ConditionRead]
    prescriptions: list[PrescriptionRead]
    clinical_notes: list[ClinicalNoteRead]
