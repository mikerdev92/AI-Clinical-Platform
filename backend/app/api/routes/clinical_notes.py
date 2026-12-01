from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request, status
from sqlalchemy import select

from app.api.deps import AdminOrDoctor, CurrentUser, DbSession, WriteUser, client_ip
from app.api.helpers import ensure_encounter_belongs_to_patient, get_patient_or_404
from app.core.audit import write_audit
from app.models.clinical_note import ClinicalNote
from app.schemas.clinical_note import ClinicalNoteCreate, ClinicalNoteRead, ClinicalNoteUpdate

router = APIRouter()


@router.get("", response_model=list[ClinicalNoteRead])
def list_notes(
    db: DbSession,
    _: CurrentUser,
    patient_id: UUID | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[ClinicalNote]:
    stmt = select(ClinicalNote).order_by(ClinicalNote.created_at.desc())
    if patient_id:
        stmt = stmt.where(ClinicalNote.patient_id == patient_id)
    return list(db.scalars(stmt.offset(skip).limit(limit)).all())


@router.post("", response_model=ClinicalNoteRead, status_code=status.HTTP_201_CREATED)
def create_note(
    payload: ClinicalNoteCreate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> ClinicalNote:
    get_patient_or_404(db, payload.patient_id)
    ensure_encounter_belongs_to_patient(
        db, patient_id=payload.patient_id, encounter_id=payload.encounter_id
    )
    note = ClinicalNote(**payload.model_dump(), author_id=user.id)
    db.add(note)
    db.flush()
    write_audit(
        db,
        actor=user,
        action="create",
        resource_type="clinical_note",
        resource_id=note.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(note)
    return note


@router.get("/{note_id}", response_model=ClinicalNoteRead)
def get_note(note_id: UUID, db: DbSession, _: CurrentUser) -> ClinicalNote:
    note = db.get(ClinicalNote, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Clinical note not found")
    return note


@router.patch("/{note_id}", response_model=ClinicalNoteRead)
def update_note(
    note_id: UUID,
    payload: ClinicalNoteUpdate,
    db: DbSession,
    user: WriteUser,
    request: Request,
) -> ClinicalNote:
    note = db.get(ClinicalNote, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Clinical note not found")
    data = payload.model_dump(exclude_unset=True)
    if "encounter_id" in data:
        ensure_encounter_belongs_to_patient(
            db, patient_id=note.patient_id, encounter_id=data["encounter_id"]
        )
    for key, value in data.items():
        setattr(note, key, value)
    write_audit(
        db,
        actor=user,
        action="update",
        resource_type="clinical_note",
        resource_id=note.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(note)
    return note


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    note_id: UUID,
    db: DbSession,
    user: AdminOrDoctor,
    request: Request,
) -> None:
    note = db.get(ClinicalNote, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Clinical note not found")
    write_audit(
        db,
        actor=user,
        action="delete",
        resource_type="clinical_note",
        resource_id=note.id,
        ip_address=client_ip(request),
    )
    db.delete(note)
    db.commit()
