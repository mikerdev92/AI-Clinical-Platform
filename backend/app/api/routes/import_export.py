from uuid import UUID

from fastapi import APIRouter, Request
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import AdminOrDoctor, CurrentUser, DbSession, client_ip
from app.core.audit import write_audit
from app.models.clinical_note import ClinicalNote
from app.models.condition import Condition
from app.models.encounter import Encounter
from app.models.medication import Medication, Prescription
from app.models.patient import Patient
from app.models.user import User
from app.schemas.clinical_note import ClinicalNoteRead
from app.schemas.condition import ConditionRead
from app.schemas.encounter import EncounterRead
from app.schemas.import_export import DatasetExport, DatasetImport, ImportResult
from app.schemas.medication import MedicationRead, PrescriptionRead
from app.schemas.patient import PatientRead

router = APIRouter()


@router.get("/export/json", response_model=DatasetExport)
def export_json(db: DbSession, _: CurrentUser) -> DatasetExport:
    patients = list(db.scalars(select(Patient).order_by(Patient.mrn)).all())
    encounters = list(db.scalars(select(Encounter).order_by(Encounter.started_at)).all())
    conditions = list(db.scalars(select(Condition)).all())
    medications = list(db.scalars(select(Medication).order_by(Medication.name_en)).all())
    prescriptions = list(
        db.scalars(select(Prescription).options(selectinload(Prescription.medication))).all()
    )
    notes = list(db.scalars(select(ClinicalNote)).all())
    return DatasetExport(
        patients=[PatientRead.model_validate(p) for p in patients],
        encounters=[EncounterRead.model_validate(e) for e in encounters],
        conditions=[ConditionRead.model_validate(c) for c in conditions],
        medications=[MedicationRead.model_validate(m) for m in medications],
        prescriptions=[PrescriptionRead.model_validate(p) for p in prescriptions],
        clinical_notes=[ClinicalNoteRead.model_validate(n) for n in notes],
    )


@router.post("/import/json", response_model=ImportResult)
def import_json(
    payload: DatasetImport,
    db: DbSession,
    user: AdminOrDoctor,
    request: Request,
) -> ImportResult:
    """Import a Phase 1 dataset, remapping source IDs for round-trip support."""
    result = ImportResult()
    patient_map: dict[UUID, UUID] = {}
    encounter_map: dict[UUID, UUID] = {}
    medication_map: dict[UUID, UUID] = {}

    for item in payload.medications:
        existing = None
        if item.code:
            existing = db.scalar(select(Medication).where(Medication.code == item.code))
        if existing is None:
            existing = db.scalar(select(Medication).where(Medication.name_en == item.name_en))
        if existing:
            if item.id:
                medication_map[item.id] = existing.id
            continue
        data = item.model_dump(exclude={"id"})
        med = Medication(**data)
        db.add(med)
        db.flush()
        if item.id:
            medication_map[item.id] = med.id
        result.medications += 1

    for item in payload.patients:
        existing = db.scalar(select(Patient).where(Patient.mrn == item.mrn))
        if existing:
            if item.id:
                patient_map[item.id] = existing.id
            result.errors.append(f"Skipped existing patient MRN {item.mrn}")
            continue
        patient = Patient(**item.model_dump(exclude={"id"}))
        db.add(patient)
        db.flush()
        if item.id:
            patient_map[item.id] = patient.id
        result.patients += 1

    for item in payload.encounters:
        try:
            new_patient_id = patient_map.get(item.patient_id, item.patient_id)
            if not db.get(Patient, new_patient_id):
                raise ValueError(f"Unknown patient_id {item.patient_id}")
            data = item.model_dump(exclude={"id"})
            data["patient_id"] = new_patient_id
            # Attending doctor may not exist in target DB; fall back to importer.
            doctor_id = data.get("attending_doctor_id")
            if not doctor_id or not db.get(User, doctor_id):
                data["attending_doctor_id"] = user.id
            encounter = Encounter(**data)
            db.add(encounter)
            db.flush()
            if item.id:
                encounter_map[item.id] = encounter.id
            result.encounters += 1
        except Exception as exc:  # noqa: BLE001
            result.errors.append(f"Encounter import failed: {exc}")

    for item in payload.conditions:
        try:
            new_patient_id = patient_map.get(item.patient_id, item.patient_id)
            new_encounter_id = (
                encounter_map.get(item.encounter_id, item.encounter_id)
                if item.encounter_id
                else None
            )
            if not db.get(Patient, new_patient_id):
                raise ValueError(f"Unknown patient_id {item.patient_id}")
            if new_encounter_id and not db.get(Encounter, new_encounter_id):
                raise ValueError(f"Unknown encounter_id {item.encounter_id}")
            data = item.model_dump(exclude={"id"})
            data["patient_id"] = new_patient_id
            data["encounter_id"] = new_encounter_id
            condition = Condition(**data)
            db.add(condition)
            db.flush()
            result.conditions += 1
        except Exception as exc:  # noqa: BLE001
            result.errors.append(f"Condition import failed: {exc}")

    for item in payload.prescriptions:
        try:
            new_patient_id = patient_map.get(item.patient_id, item.patient_id)
            new_encounter_id = (
                encounter_map.get(item.encounter_id, item.encounter_id)
                if item.encounter_id
                else None
            )
            new_med_id = medication_map.get(item.medication_id, item.medication_id)
            if not db.get(Patient, new_patient_id):
                raise ValueError(f"Unknown patient_id {item.patient_id}")
            if not db.get(Medication, new_med_id):
                raise ValueError(f"Unknown medication_id {item.medication_id}")
            data = item.model_dump(exclude={"id"})
            data["patient_id"] = new_patient_id
            data["encounter_id"] = new_encounter_id
            data["medication_id"] = new_med_id
            prescription = Prescription(**data)
            db.add(prescription)
            db.flush()
            result.prescriptions += 1
        except Exception as exc:  # noqa: BLE001
            result.errors.append(f"Prescription import failed: {exc}")

    for item in payload.clinical_notes:
        try:
            new_patient_id = patient_map.get(item.patient_id, item.patient_id)
            new_encounter_id = (
                encounter_map.get(item.encounter_id, item.encounter_id)
                if item.encounter_id
                else None
            )
            if not db.get(Patient, new_patient_id):
                raise ValueError(f"Unknown patient_id {item.patient_id}")
            data = item.model_dump(exclude={"id"})
            data["patient_id"] = new_patient_id
            data["encounter_id"] = new_encounter_id
            note = ClinicalNote(**data, author_id=user.id)
            db.add(note)
            db.flush()
            result.clinical_notes += 1
        except Exception as exc:  # noqa: BLE001
            result.errors.append(f"Clinical note import failed: {exc}")

    write_audit(
        db,
        actor=user,
        action="import",
        resource_type="dataset",
        detail=result.model_dump_json(),
        ip_address=client_ip(request),
    )
    db.commit()
    return result
