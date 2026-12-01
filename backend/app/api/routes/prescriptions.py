from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import AdminOrDoctor, CurrentUser, DbSession, WriteUser, client_ip
from app.api.helpers import (
    ensure_encounter_belongs_to_patient,
    get_medication_or_404,
    get_patient_or_404,
)
from app.core.audit import write_audit
from app.models.medication import Prescription
from app.schemas.medication import PrescriptionCreate, PrescriptionRead, PrescriptionUpdate

router = APIRouter()


@router.get("", response_model=list[PrescriptionRead])
def list_prescriptions(
    db: DbSession,
    _: CurrentUser,
    patient_id: UUID | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[Prescription]:
    stmt = (
        select(Prescription)
        .options(selectinload(Prescription.medication))
        .order_by(Prescription.authored_on.desc())
    )
    if patient_id:
        stmt = stmt.where(Prescription.patient_id == patient_id)
    return list(db.scalars(stmt.offset(skip).limit(limit)).all())


@router.post("", response_model=PrescriptionRead, status_code=status.HTTP_201_CREATED)
def create_prescription(
    payload: PrescriptionCreate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> Prescription:
    get_patient_or_404(db, payload.patient_id)
    get_medication_or_404(db, payload.medication_id)
    ensure_encounter_belongs_to_patient(
        db, patient_id=payload.patient_id, encounter_id=payload.encounter_id
    )
    prescription = Prescription(**payload.model_dump())
    db.add(prescription)
    db.flush()
    write_audit(
        db,
        actor=user,
        action="create",
        resource_type="prescription",
        resource_id=prescription.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(prescription)
    return db.scalar(
        select(Prescription)
        .options(selectinload(Prescription.medication))
        .where(Prescription.id == prescription.id)
    )


@router.get("/{prescription_id}", response_model=PrescriptionRead)
def get_prescription(prescription_id: UUID, db: DbSession, _: CurrentUser) -> Prescription:
    prescription = db.scalar(
        select(Prescription)
        .options(selectinload(Prescription.medication))
        .where(Prescription.id == prescription_id)
    )
    if not prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")
    return prescription


@router.patch("/{prescription_id}", response_model=PrescriptionRead)
def update_prescription(
    prescription_id: UUID,
    payload: PrescriptionUpdate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> Prescription:
    prescription = db.get(Prescription, prescription_id)
    if not prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")
    data = payload.model_dump(exclude_unset=True)
    if "medication_id" in data:
        get_medication_or_404(db, data["medication_id"])
    if "encounter_id" in data:
        ensure_encounter_belongs_to_patient(
            db, patient_id=prescription.patient_id, encounter_id=data["encounter_id"]
        )
    for key, value in data.items():
        setattr(prescription, key, value)
    write_audit(
        db,
        actor=user,
        action="update",
        resource_type="prescription",
        resource_id=prescription.id,
        ip_address=client_ip(request),
    )
    db.commit()
    return db.scalar(
        select(Prescription)
        .options(selectinload(Prescription.medication))
        .where(Prescription.id == prescription.id)
    )


@router.delete("/{prescription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prescription(
    prescription_id: UUID,
    db: DbSession,
    user: AdminOrDoctor,
    request: Request,
) -> None:
    prescription = db.get(Prescription, prescription_id)
    if not prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")
    write_audit(
        db,
        actor=user,
        action="delete",
        resource_type="prescription",
        resource_id=prescription.id,
        ip_address=client_ip(request),
    )
    db.delete(prescription)
    db.commit()
