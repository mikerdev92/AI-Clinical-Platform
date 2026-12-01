import logging
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import OperationalError

from app.api.routes import api_router
from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.models import (  # noqa: F401 — register metadata
    AuditLog,
    ClinicalNote,
    Condition,
    Encounter,
    Medication,
    Patient,
    Prescription,
    User,
)
from app.services.seed import seed_database

logger = logging.getLogger("uvicorn.error")
settings = get_settings()

app = FastAPI(
    title="AI Clinical — Phase 1 API",
    description="Healthcare data foundation: patients, encounters, diagnoses, medications, notes.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.on_event("startup")
def on_startup() -> None:
    for attempt in range(30):
        try:
            Base.metadata.create_all(bind=engine)
            break
        except OperationalError:
            logger.warning("Database not ready (attempt %s/30), retrying...", attempt + 1)
            time.sleep(2)
    else:
        raise RuntimeError("Could not connect to the database")

    if settings.seed_on_startup:
        db = SessionLocal()
        try:
            seed_database(db)
        finally:
            db.close()
