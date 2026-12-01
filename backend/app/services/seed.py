from datetime import date, datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.clinical_note import ClinicalNote, ClinicalNoteType
from app.models.condition import Condition, ConditionClinicalStatus
from app.models.encounter import Encounter, EncounterClass, EncounterStatus
from app.models.medication import Medication, Prescription, PrescriptionStatus
from app.models.patient import AdministrativeGender, Patient
from app.models.user import User, UserRole


def seed_database(db: Session) -> None:
    """Insert synthetic bilingual demo data if the database is empty."""
    existing = db.scalar(select(User).limit(1))
    if existing:
        return

    admin = User(
        email="admin@clinical.local",
        hashed_password=get_password_hash("admin123"),
        full_name="Admin User",
        role=UserRole.admin,
        locale="en",
    )
    doctor = User(
        email="doctor@clinical.local",
        hashed_password=get_password_hash("doctor123"),
        full_name="Dr. Olena Kovalenko",
        role=UserRole.doctor,
        locale="uk",
    )
    nurse = User(
        email="nurse@clinical.local",
        hashed_password=get_password_hash("nurse123"),
        full_name="Nurse Ivan Petrenko",
        role=UserRole.nurse,
        locale="uk",
    )
    db.add_all([admin, doctor, nurse])
    db.flush()

    meds = [
        Medication(
            code="ATC-C09AA02",
            name_en="Enalapril",
            name_uk="Еналаприл",
            form="tablet",
            strength="10 mg",
        ),
        Medication(
            code="ATC-A10BA02",
            name_en="Metformin",
            name_uk="Метформін",
            form="tablet",
            strength="500 mg",
        ),
        Medication(
            code="ATC-R03AC02",
            name_en="Salbutamol",
            name_uk="Сальбутамол",
            form="inhaler",
            strength="100 mcg",
        ),
    ]
    db.add_all(meds)
    db.flush()

    patient1 = Patient(
        mrn="UA-10001",
        given_name="Maria",
        family_name="Shevchenko",
        given_name_uk="Марія",
        family_name_uk="Шевченко",
        birth_date=date(1984, 3, 12),
        gender=AdministrativeGender.female,
        phone="+380501112233",
        email="maria.synthetic@example.ua",
        address_line="vul. Khreshchatyk 1",
        city="Kyiv",
        region="Kyiv",
        postal_code="01001",
        country="UA",
        notes="Synthetic patient for Phase 1 testing.",
        notes_uk="Синтетичний пацієнт для тестування Фази 1.",
    )
    patient2 = Patient(
        mrn="UA-10002",
        given_name="Andriy",
        family_name="Bondarenko",
        given_name_uk="Андрій",
        family_name_uk="Бондаренко",
        birth_date=date(1975, 11, 2),
        gender=AdministrativeGender.male,
        phone="+380671234567",
        city="Lviv",
        region="Lviv",
        country="UA",
        notes="Synthetic hypertensive / diabetic profile.",
        notes_uk="Синтетичний профіль гіпертонії / діабету.",
    )
    db.add_all([patient1, patient2])
    db.flush()

    enc1 = Encounter(
        patient_id=patient1.id,
        attending_doctor_id=doctor.id,
        status=EncounterStatus.finished,
        encounter_class=EncounterClass.ambulatory,
        reason_en="Follow-up for asthma",
        reason_uk="Контроль бронхіальної астми",
        started_at=datetime(2025, 10, 14, 9, 0, tzinfo=timezone.utc),
        ended_at=datetime(2025, 10, 14, 9, 30, tzinfo=timezone.utc),
        location="Outpatient Clinic A",
        summary="Stable asthma; inhaler technique reviewed.",
    )
    enc2 = Encounter(
        patient_id=patient2.id,
        attending_doctor_id=doctor.id,
        status=EncounterStatus.finished,
        encounter_class=EncounterClass.ambulatory,
        reason_en="Hypertension and diabetes review",
        reason_uk="Огляд з приводу гіпертензії та діабету",
        started_at=datetime(2025, 11, 3, 11, 0, tzinfo=timezone.utc),
        ended_at=datetime(2025, 11, 3, 11, 45, tzinfo=timezone.utc),
        location="Cardiology Room 2",
        summary="BP improved; continue ACE inhibitor and metformin.",
    )
    db.add_all([enc1, enc2])
    db.flush()

    conditions = [
        Condition(
            patient_id=patient1.id,
            encounter_id=enc1.id,
            code="J45.9",
            display_en="Asthma, unspecified",
            display_uk="Бронхіальна астма, неуточнена",
            clinical_status=ConditionClinicalStatus.active,
            onset_date=date(2019, 5, 1),
        ),
        Condition(
            patient_id=patient2.id,
            encounter_id=enc2.id,
            code="I10",
            display_en="Essential (primary) hypertension",
            display_uk="Есенціальна (первинна) гіпертензія",
            clinical_status=ConditionClinicalStatus.active,
            onset_date=date(2018, 1, 15),
        ),
        Condition(
            patient_id=patient2.id,
            encounter_id=enc2.id,
            code="E11.9",
            display_en="Type 2 diabetes mellitus without complications",
            display_uk="Цукровий діабет 2 типу без ускладнень",
            clinical_status=ConditionClinicalStatus.active,
            onset_date=date(2020, 6, 20),
        ),
    ]
    db.add_all(conditions)

    prescriptions = [
        Prescription(
            patient_id=patient1.id,
            encounter_id=enc1.id,
            medication_id=meds[2].id,
            status=PrescriptionStatus.active,
            dosage_instruction="2 puffs as needed",
            dosage_instruction_uk="2 вдихи за потреби",
            authored_on=date(2025, 10, 14),
        ),
        Prescription(
            patient_id=patient2.id,
            encounter_id=enc2.id,
            medication_id=meds[0].id,
            status=PrescriptionStatus.active,
            dosage_instruction="10 mg once daily",
            dosage_instruction_uk="10 мг 1 раз на добу",
            authored_on=date(2025, 11, 3),
        ),
        Prescription(
            patient_id=patient2.id,
            encounter_id=enc2.id,
            medication_id=meds[1].id,
            status=PrescriptionStatus.active,
            dosage_instruction="500 mg twice daily with meals",
            dosage_instruction_uk="500 мг 2 рази на добу з їжею",
            authored_on=date(2025, 11, 3),
        ),
    ]
    db.add_all(prescriptions)

    notes = [
        ClinicalNote(
            patient_id=patient1.id,
            encounter_id=enc1.id,
            author_id=doctor.id,
            note_type=ClinicalNoteType.soap,
            title="Asthma follow-up SOAP",
            title_uk="SOAP-нотатка: контроль астми",
            body=(
                "S: Occasional nighttime wheeze.\n"
                "O: SpO2 98%, clear lungs.\n"
                "A: Asthma controlled.\n"
                "P: Continue salbutamol PRN; review in 3 months."
            ),
            body_uk=(
                "S: Іноді нічний свист.\n"
                "O: SpO2 98%, легені чисті.\n"
                "A: Астма під контролем.\n"
                "P: Продовжити сальбутамол за потреби; контроль через 3 міс."
            ),
        ),
        ClinicalNote(
            patient_id=patient2.id,
            encounter_id=enc2.id,
            author_id=doctor.id,
            note_type=ClinicalNoteType.progress,
            title="Cardiometabolic progress note",
            title_uk="Прогрес-нотатка: кардіометаболічний профіль",
            body="BP 132/84. HbA1c pending. Continue current regimen. Lifestyle counseling provided.",
            body_uk="АТ 132/84. HbA1c очікується. Продовжити лікування. Надано поради щодо способу життя.",
        ),
    ]
    db.add_all(notes)
    db.commit()
