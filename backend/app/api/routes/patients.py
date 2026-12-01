from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request, status
from sqlalchemy import or_, select
from sqlalchemy.orm import selectinload

from app.api.deps import AdminOrDoctor, CurrentUser, DbSession, WriteUser, client_ip
from app.api.helpers import get_patient_or_404
from app.core.audit import write_audit
from app.models.clinical_note import ClinicalNote
from app.models.condition import Condition
from app.models.encounter import Encounter
from app.models.medication import Prescription
from app.models.patient import Patient
from app.schemas.clinical_note import ClinicalNoteRead
from app.schemas.condition import ConditionRead
from app.schemas.encounter import EncounterRead
from app.schemas.medication import PrescriptionRead
from app.schemas.patient import PatientCreate, PatientHistory, PatientRead, PatientUpdate

router = APIRouter()


@router.get("", response_model=list[PatientRead])
def list_patients(
    db: DbSession,
    _: CurrentUser,
    q: str | None = Query(default=None, description="Search MRN or name"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[Patient]:
    stmt = select(Patient).order_by(Patient.family_name, Patient.given_name)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            or_(
                Patient.mrn.ilike(like),
                Patient.given_name.ilike(like),
                Patient.family_name.ilike(like),
                Patient.given_name_uk.ilike(like),
                Patient.family_name_uk.ilike(like),
            )
        )
    return list(db.scalars(stmt.offset(skip).limit(limit)).all())


@router.post("", response_model=PatientRead, status_code=status.HTTP_201_CREATED)
def create_patient(
    payload: PatientCreate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> Patient:
    existing = db.scalar(select(Patient).where(Patient.mrn == payload.mrn))
    if existing:
        raise HTTPException(status_code=400, detail="MRN already exists")
    patient = Patient(**payload.model_dump())
    db.add(patient)
    db.flush()
    write_audit(
        db,
        actor=user,
        action="create",
        resource_type="patient",
        resource_id=patient.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(patient)
    return patient


@router.get("/{patient_id}", response_model=PatientRead)
def get_patient(patient_id: UUID, db: DbSession, _: CurrentUser) -> Patient:
    return get_patient_or_404(db, patient_id)


@router.patch("/{patient_id}", response_model=PatientRead)
def update_patient(
    patient_id: UUID,
    payload: PatientUpdate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> Patient:
    patient = get_patient_or_404(db, patient_id)
    data = payload.model_dump(exclude_unset=True)
    if "mrn" in data and data["mrn"] != patient.mrn:
        clash = db.scalar(select(Patient).where(Patient.mrn == data["mrn"]))
        if clash:
            raise HTTPException(status_code=400, detail="MRN already exists")
    for key, value in data.items():
        setattr(patient, key, value)
    write_audit(
        db,
        actor=user,
        action="update",
        resource_type="patient",
        resource_id=patient.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(patient)
    return patient


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: UUID,
    db: DbSession,
    user: AdminOrDoctor,
    request: Request,
) -> None:
    patient = get_patient_or_404(db, patient_id)
    write_audit(
        db,
        actor=user,
        action="delete",
        resource_type="patient",
        resource_id=patient.id,
        detail=f"Deleted MRN {patient.mrn}",
        ip_address=client_ip(request),
    )
    db.delete(patient)
    db.commit()


@router.get("/{patient_id}/history", response_model=PatientHistory)
def patient_history(patient_id: UUID, db: DbSession, _: CurrentUser) -> PatientHistory:
    patient = get_patient_or_404(db, patient_id)
    encounters = list(
        db.scalars(
            select(Encounter)
            .where(Encounter.patient_id == patient_id)
            .order_by(Encounter.started_at.desc())
        ).all()
    )
    conditions = list(
        db.scalars(
            select(Condition)
            .where(Condition.patient_id == patient_id)
            .order_by(Condition.created_at.desc())
        ).all()
    )
    prescriptions = list(
        db.scalars(
            select(Prescription)
            .options(selectinload(Prescription.medication))
            .where(Prescription.patient_id == patient_id)
            .order_by(Prescription.authored_on.desc())
        ).all()
    )
    notes = list(
        db.scalars(
            select(ClinicalNote)
            .where(ClinicalNote.patient_id == patient_id)
            .order_by(ClinicalNote.created_at.desc())
        ).all()
    )
    return PatientHistory(
        patient=PatientRead.model_validate(patient),
        encounters=[EncounterRead.model_validate(e) for e in encounters],
        conditions=[ConditionRead.model_validate(c) for c in conditions],
        prescriptions=[PrescriptionRead.model_validate(p) for p in prescriptions],
        clinical_notes=[ClinicalNoteRead.model_validate(n) for n in notes],
    )
