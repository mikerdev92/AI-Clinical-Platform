from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request, status
from sqlalchemy import or_, select

from app.api.deps import AdminOrDoctor, CurrentUser, DbSession, WriteUser, client_ip
from app.core.audit import write_audit
from app.models.medication import Medication
from app.schemas.medication import MedicationCreate, MedicationRead

router = APIRouter()


@router.get("", response_model=list[MedicationRead])
def list_medications(
    db: DbSession,
    _: CurrentUser,
    q: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=300),
) -> list[Medication]:
    stmt = select(Medication).order_by(Medication.name_en)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            or_(
                Medication.name_en.ilike(like),
                Medication.name_uk.ilike(like),
                Medication.code.ilike(like),
            )
        )
    return list(db.scalars(stmt.offset(skip).limit(limit)).all())


@router.post("", response_model=MedicationRead, status_code=status.HTTP_201_CREATED)
def create_medication(
    payload: MedicationCreate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> Medication:
    medication = Medication(**payload.model_dump())
    db.add(medication)
    db.flush()
    write_audit(
        db,
        actor=user,
        action="create",
        resource_type="medication",
        resource_id=medication.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(medication)
    return medication


@router.get("/{medication_id}", response_model=MedicationRead)
def get_medication(medication_id: UUID, db: DbSession, _: CurrentUser) -> Medication:
    medication = db.get(Medication, medication_id)
    if not medication:
        raise HTTPException(status_code=404, detail="Medication not found")
    return medication


@router.delete("/{medication_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_medication(
    medication_id: UUID,
    db: DbSession,
    user: AdminOrDoctor,
    request: Request,
) -> None:
    medication = db.get(Medication, medication_id)
    if not medication:
        raise HTTPException(status_code=404, detail="Medication not found")
    write_audit(
        db,
        actor=user,
        action="delete",
        resource_type="medication",
        resource_id=medication.id,
        ip_address=client_ip(request),
    )
    db.delete(medication)
    db.commit()
