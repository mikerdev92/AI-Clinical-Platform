from uuid import UUID

from fastapi import APIRouter, Query, Request, status
from sqlalchemy import select

from app.api.deps import AdminOrDoctor, CurrentUser, DbSession, WriteUser, client_ip
from app.api.helpers import get_encounter_or_404, get_patient_or_404
from app.core.audit import write_audit
from app.models.encounter import Encounter
from app.schemas.encounter import EncounterCreate, EncounterRead, EncounterUpdate

router = APIRouter()


@router.get("", response_model=list[EncounterRead])
def list_encounters(
    db: DbSession,
    _: CurrentUser,
    patient_id: UUID | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[Encounter]:
    stmt = select(Encounter).order_by(Encounter.started_at.desc())
    if patient_id:
        stmt = stmt.where(Encounter.patient_id == patient_id)
    return list(db.scalars(stmt.offset(skip).limit(limit)).all())


@router.post("", response_model=EncounterRead, status_code=status.HTTP_201_CREATED)
def create_encounter(
    payload: EncounterCreate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> Encounter:
    get_patient_or_404(db, payload.patient_id)
    if payload.attending_doctor_id is None:
        payload = payload.model_copy(update={"attending_doctor_id": user.id})
    encounter = Encounter(**payload.model_dump())
    db.add(encounter)
    db.flush()
    write_audit(
        db,
        actor=user,
        action="create",
        resource_type="encounter",
        resource_id=encounter.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(encounter)
    return encounter


@router.get("/{encounter_id}", response_model=EncounterRead)
def get_encounter(encounter_id: UUID, db: DbSession, _: CurrentUser) -> Encounter:
    return get_encounter_or_404(db, encounter_id)


@router.patch("/{encounter_id}", response_model=EncounterRead)
def update_encounter(
    encounter_id: UUID,
    payload: EncounterUpdate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> Encounter:
    encounter = get_encounter_or_404(db, encounter_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(encounter, key, value)
    write_audit(
        db,
        actor=user,
        action="update",
        resource_type="encounter",
        resource_id=encounter.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(encounter)
    return encounter


@router.delete("/{encounter_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_encounter(
    encounter_id: UUID,
    db: DbSession,
    user: AdminOrDoctor,
    request: Request,
) -> None:
    encounter = get_encounter_or_404(db, encounter_id)
    write_audit(
        db,
        actor=user,
        action="delete",
        resource_type="encounter",
        resource_id=encounter.id,
        ip_address=client_ip(request),
    )
    db.delete(encounter)
    db.commit()
