# AI Clinical — Phase 1 MVP

Healthcare data foundation for the Ukrainian medical market: PostgreSQL schema, FastAPI APIs (JWT RBAC + audit), synthetic bilingual seed data, JSON import/export, and a simple Next.js data-entry UI.

Phase 2 (full UX) and Phase 3 (AI assistant) are intentionally out of scope.

## Stack

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL
- **Frontend:** Next.js 16, TypeScript, Tailwind CSS
- **Ops:** Docker Compose (`db` + `api`)

## Quick start

### 1. API + database

```bash
docker compose up --build -d
```

- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

Copy `frontend/.env.local.example` to `.env.local` if needed (`NEXT_PUBLIC_API_URL=http://localhost:8000`).

## Demo users (seeded)

| Email | Password | Role |
| --- | --- | --- |
| doctor@clinical.local | doctor123 | doctor |
| admin@clinical.local | admin123 | admin |
| nurse@clinical.local | nurse123 | nurse |

Synthetic patients `UA-10001` / `UA-10002` include EN/UK demographics, encounters, ICD-style diagnoses, medications, prescriptions, and clinical notes.

## Phase 1 capabilities

- Patient profiles with bilingual fields
- Encounters (visits), conditions, medication catalog, prescriptions, clinical notes
- Patient history timeline API: `GET /patients/{id}/history`
- JWT auth + role checks + audit logging on writes
- `GET /export/json` and `POST /import/json`
- FHIR-inspired resource shapes (not a full FHIR server)

## Project layout

```
backend/          FastAPI application
frontend/         Next.js data-entry UI
requirements/     Product brief + development plan
docker-compose.yml
```

## Notes

- Use only synthetic / de-identified data in this phase.
- Set a strong `SECRET_KEY` before any non-local deployment (see `.env.example`).
