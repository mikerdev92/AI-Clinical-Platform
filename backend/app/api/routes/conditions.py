from uuid import UUID

from fastapi import APIRouter, Query, Request, status
from sqlalchemy import select

from app.api.deps import AdminOrDoctor, CurrentUser, DbSession, WriteUser, client_ip
from app.api.helpers import ensure_encounter_belongs_to_patient, get_patient_or_404
from app.core.audit import write_audit
from app.models.condition import Condition
from app.schemas.condition import ConditionCreate, ConditionRead, ConditionUpdate

router = APIRouter()


@router.get("", response_model=list[ConditionRead])
def list_conditions(
    db: DbSession,
    _: CurrentUser,
    patient_id: UUID | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[Condition]:
    stmt = select(Condition).order_by(Condition.created_at.desc())
    if patient_id:
        stmt = stmt.where(Condition.patient_id == patient_id)
    return list(db.scalars(stmt.offset(skip).limit(limit)).all())


@router.post("", response_model=ConditionRead, status_code=status.HTTP_201_CREATED)
def create_condition(
    payload: ConditionCreate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> Condition:
    get_patient_or_404(db, payload.patient_id)
    ensure_encounter_belongs_to_patient(
        db, patient_id=payload.patient_id, encounter_id=payload.encounter_id
    )
    condition = Condition(**payload.model_dump())
    db.add(condition)
    db.flush()
    write_audit(
        db,
        actor=user,
        action="create",
        resource_type="condition",
        resource_id=condition.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(condition)
    return condition


@router.get("/{condition_id}", response_model=ConditionRead)
def get_condition(condition_id: UUID, db: DbSession, _: CurrentUser) -> Condition:
    condition = db.get(Condition, condition_id)
    if not condition:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Condition not found")
    return condition


@router.patch("/{condition_id}", response_model=ConditionRead)
def update_condition(
    condition_id: UUID,
    payload: ConditionUpdate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> Condition:
    from fastapi import HTTPException

    condition = db.get(Condition, condition_id)
    if not condition:
        raise HTTPException(status_code=404, detail="Condition not found")
    data = payload.model_dump(exclude_unset=True)
    if "encounter_id" in data:
        ensure_encounter_belongs_to_patient(
            db, patient_id=condition.patient_id, encounter_id=data["encounter_id"]
        )
    for key, value in data.items():
        setattr(condition, key, value)
    write_audit(
        db,
        actor=user,
        action="update",
        resource_type="condition",
        resource_id=condition.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(condition)
    return condition


@router.delete("/{condition_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_condition(
    condition_id: UUID,
    db: DbSession,
    user: AdminOrDoctor,
    request: Request,
) -> None:
    from fastapi import HTTPException

    condition = db.get(Condition, condition_id)
    if not condition:
        raise HTTPException(status_code=404, detail="Condition not found")
    write_audit(
        db,
        actor=user,
        action="delete",
        resource_type="condition",
        resource_id=condition.id,
        ip_address=client_ip(request),
    )
    db.delete(condition)
    db.commit()
