from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.clinical_note import ClinicalNoteType
from app.models.condition import ConditionClinicalStatus
from app.models.encounter import EncounterClass, EncounterStatus
from app.models.medication import PrescriptionStatus
from app.models.patient import AdministrativeGender
from app.schemas.clinical_note import ClinicalNoteRead
from app.schemas.condition import ConditionRead
from app.schemas.encounter import EncounterRead
from app.schemas.medication import MedicationRead, PrescriptionRead
from app.schemas.patient import PatientRead


class DatasetExport(BaseModel):
    patients: list[PatientRead] = Field(default_factory=list)
    encounters: list[EncounterRead] = Field(default_factory=list)
    conditions: list[ConditionRead] = Field(default_factory=list)
    medications: list[MedicationRead] = Field(default_factory=list)
    prescriptions: list[PrescriptionRead] = Field(default_factory=list)
    clinical_notes: list[ClinicalNoteRead] = Field(default_factory=list)


class ImportPatient(BaseModel):
    id: UUID | None = None
    mrn: str
    given_name: str
    family_name: str
    given_name_uk: str | None = None
    family_name_uk: str | None = None
    birth_date: date
    gender: AdministrativeGender
    phone: str | None = None
    email: str | None = None
    address_line: str | None = None
    city: str | None = None
    region: str | None = None
    postal_code: str | None = None
    country: str = "UA"
    notes: str | None = None
    notes_uk: str | None = None


class ImportEncounter(BaseModel):
    id: UUID | None = None
    patient_id: UUID
    attending_doctor_id: UUID | None = None
    status: EncounterStatus = EncounterStatus.finished
    encounter_class: EncounterClass = EncounterClass.ambulatory
    reason_en: str | None = None
    reason_uk: str | None = None
    started_at: datetime
    ended_at: datetime | None = None
    location: str | None = None
    summary: str | None = None


class ImportCondition(BaseModel):
    id: UUID | None = None
    patient_id: UUID
    encounter_id: UUID | None = None
    code: str
    display_en: str
    display_uk: str | None = None
    clinical_status: ConditionClinicalStatus = ConditionClinicalStatus.active
    onset_date: date | None = None
    notes: str | None = None


class ImportMedication(BaseModel):
    id: UUID | None = None
    code: str | None = None
    name_en: str
    name_uk: str | None = None
    form: str | None = None
    strength: str | None = None


class ImportPrescription(BaseModel):
    id: UUID | None = None
    patient_id: UUID
    encounter_id: UUID | None = None
    medication_id: UUID
    status: PrescriptionStatus = PrescriptionStatus.active
    dosage_instruction: str | None = None
    dosage_instruction_uk: str | None = None
    authored_on: date
    notes: str | None = None


class ImportClinicalNote(BaseModel):
    id: UUID | None = None
    patient_id: UUID
    encounter_id: UUID | None = None
    note_type: ClinicalNoteType = ClinicalNoteType.progress
    title: str
    title_uk: str | None = None
    body: str
    body_uk: str | None = None


class DatasetImport(BaseModel):
    patients: list[ImportPatient] = Field(default_factory=list)
    encounters: list[ImportEncounter] = Field(default_factory=list)
    conditions: list[ImportCondition] = Field(default_factory=list)
    medications: list[ImportMedication] = Field(default_factory=list)
    prescriptions: list[ImportPrescription] = Field(default_factory=list)
    clinical_notes: list[ImportClinicalNote] = Field(default_factory=list)


class ImportResult(BaseModel):
    patients: int = 0
    encounters: int = 0
    conditions: int = 0
    medications: int = 0
    prescriptions: int = 0
    clinical_notes: int = 0
    errors: list[str] = Field(default_factory=list)
