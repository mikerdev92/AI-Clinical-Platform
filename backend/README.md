# Backend (Phase 1)

FastAPI service for patient records, encounters, diagnoses, medications, prescriptions, clinical notes, audit logging, and JSON import/export.

## Run with Docker Compose

From the repository root:

```bash
docker compose up --build
```

## Local development (without Compose API container)

1. Start Postgres (Compose `db` service is enough).
2. Set `DATABASE_URL=postgresql+psycopg2://clinical:clinical@localhost:5432/clinical`
3. Install deps: `pip install -r requirements.txt`
4. Run: `uvicorn app.main:app --reload --port 8000`

Tables are created on startup; set `SEED_ON_STARTUP=true` to load demo users and synthetic patients.

## Alembic

```bash
alembic upgrade head
```

Startup also calls `Base.metadata.create_all` for a frictionless MVP boot.
