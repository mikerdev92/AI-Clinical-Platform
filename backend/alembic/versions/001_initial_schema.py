"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-03-01 00:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column(
            "role",
            sa.Enum("admin", "doctor", "nurse", name="user_role"),
            nullable=False,
        ),
        sa.Column("locale", sa.String(10), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "patients",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("mrn", sa.String(64), nullable=False),
        sa.Column("given_name", sa.String(128), nullable=False),
        sa.Column("family_name", sa.String(128), nullable=False),
        sa.Column("given_name_uk", sa.String(128)),
        sa.Column("family_name_uk", sa.String(128)),
        sa.Column("birth_date", sa.Date(), nullable=False),
        sa.Column(
            "gender",
            sa.Enum("male", "female", "other", "unknown", name="administrative_gender"),
            nullable=False,
        ),
        sa.Column("phone", sa.String(32)),
        sa.Column("email", sa.String(255)),
        sa.Column("address_line", sa.String(255)),
        sa.Column("city", sa.String(128)),
        sa.Column("region", sa.String(128)),
        sa.Column("postal_code", sa.String(32)),
        sa.Column("country", sa.String(2), nullable=False),
        sa.Column("notes", sa.Text()),
        sa.Column("notes_uk", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_patients_mrn", "patients", ["mrn"], unique=True)

    op.create_table(
        "medications",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("code", sa.String(64)),
        sa.Column("name_en", sa.String(255), nullable=False),
        sa.Column("name_uk", sa.String(255)),
        sa.Column("form", sa.String(128)),
        sa.Column("strength", sa.String(128)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_medications_code", "medications", ["code"])

    op.create_table(
        "encounters",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False),
        sa.Column("attending_doctor_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column(
            "status",
            sa.Enum("planned", "in_progress", "finished", "cancelled", name="encounter_status"),
            nullable=False,
        ),
        sa.Column(
            "encounter_class",
            sa.Enum("ambulatory", "emergency", "inpatient", "virtual", name="encounter_class"),
            nullable=False,
        ),
        sa.Column("reason_en", sa.String(512)),
        sa.Column("reason_uk", sa.String(512)),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True)),
        sa.Column("location", sa.String(255)),
        sa.Column("summary", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_encounters_patient_id", "encounters", ["patient_id"])
    op.create_index("ix_encounters_attending_doctor_id", "encounters", ["attending_doctor_id"])

    op.create_table(
        "conditions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False),
        sa.Column("encounter_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("encounters.id", ondelete="SET NULL")),
        sa.Column("code", sa.String(32), nullable=False),
        sa.Column("display_en", sa.String(512), nullable=False),
        sa.Column("display_uk", sa.String(512)),
        sa.Column(
            "clinical_status",
            sa.Enum(
                "active",
                "recurrence",
                "relapse",
                "inactive",
                "remission",
                "resolved",
                name="condition_clinical_status",
            ),
            nullable=False,
        ),
        sa.Column("onset_date", sa.Date()),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_conditions_patient_id", "conditions", ["patient_id"])
    op.create_index("ix_conditions_encounter_id", "conditions", ["encounter_id"])
    op.create_index("ix_conditions_code", "conditions", ["code"])

    op.create_table(
        "prescriptions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False),
        sa.Column("encounter_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("encounters.id", ondelete="SET NULL")),
        sa.Column("medication_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("medications.id", ondelete="RESTRICT"), nullable=False),
        sa.Column(
            "status",
            sa.Enum("active", "completed", "stopped", "draft", name="prescription_status"),
            nullable=False,
        ),
        sa.Column("dosage_instruction", sa.String(512)),
        sa.Column("dosage_instruction_uk", sa.String(512)),
        sa.Column("authored_on", sa.Date(), nullable=False),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_prescriptions_patient_id", "prescriptions", ["patient_id"])
    op.create_index("ix_prescriptions_encounter_id", "prescriptions", ["encounter_id"])
    op.create_index("ix_prescriptions_medication_id", "prescriptions", ["medication_id"])

    op.create_table(
        "clinical_notes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False),
        sa.Column("encounter_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("encounters.id", ondelete="SET NULL")),
        sa.Column("author_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column(
            "note_type",
            sa.Enum("progress", "soap", "discharge", "consult", "other", name="clinical_note_type"),
            nullable=False,
        ),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("title_uk", sa.String(255)),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("body_uk", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_clinical_notes_patient_id", "clinical_notes", ["patient_id"])
    op.create_index("ix_clinical_notes_encounter_id", "clinical_notes", ["encounter_id"])
    op.create_index("ix_clinical_notes_author_id", "clinical_notes", ["author_id"])

    op.create_table(
        "audit_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("actor_id", postgresql.UUID(as_uuid=True)),
        sa.Column("actor_email", sa.String(255)),
        sa.Column("action", sa.String(64), nullable=False),
        sa.Column("resource_type", sa.String(64), nullable=False),
        sa.Column("resource_id", sa.String(64)),
        sa.Column("detail", sa.Text()),
        sa.Column("ip_address", sa.String(64)),
        sa.Column("meta", postgresql.JSONB()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_audit_logs_actor_id", "audit_logs", ["actor_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])
    op.create_index("ix_audit_logs_resource_type", "audit_logs", ["resource_type"])
    op.create_index("ix_audit_logs_resource_id", "audit_logs", ["resource_id"])


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("clinical_notes")
    op.drop_table("prescriptions")
    op.drop_table("conditions")
    op.drop_table("encounters")
    op.drop_table("medications")
    op.drop_table("patients")
    op.drop_table("users")
    for name in [
        "clinical_note_type",
        "prescription_status",
        "condition_clinical_status",
        "encounter_class",
        "encounter_status",
        "administrative_gender",
        "user_role",
    ]:
        sa.Enum(name=name).drop(op.get_bind(), checkfirst=True)
