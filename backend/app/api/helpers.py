from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.encounter import Encounter
from app.models.medication import Medication
from app.models.patient import Patient


def get_patient_or_404(db: Session, patient_id: UUID) -> Patient:
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    return patient


def get_encounter_or_404(db: Session, encounter_id: UUID) -> Encounter:
    encounter = db.get(Encounter, encounter_id)
    if not encounter:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Encounter not found")
    return encounter


def ensure_encounter_belongs_to_patient(
    db: Session, *, patient_id: UUID, encounter_id: UUID | None
) -> None:
    if encounter_id is None:
        return
    encounter = get_encounter_or_404(db, encounter_id)
    if encounter.patient_id != patient_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Encounter does not belong to the specified patient",
        )


def get_medication_or_404(db: Session, medication_id: UUID) -> Medication:
    medication = db.get(Medication, medication_id)
    if not medication:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medication not found")
    return medication
