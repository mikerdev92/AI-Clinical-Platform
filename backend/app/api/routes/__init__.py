from fastapi import APIRouter

from app.api.routes import (
    auth,
    clinical_notes,
    conditions,
    encounters,
    import_export,
    medications,
    patients,
    prescriptions,
)

api_router = APIRouter()
api_router.include_router(auth.router, tags=["auth"])
api_router.include_router(patients.router, prefix="/patients", tags=["patients"])
api_router.include_router(encounters.router, prefix="/encounters", tags=["encounters"])
api_router.include_router(conditions.router, prefix="/conditions", tags=["conditions"])
api_router.include_router(medications.router, prefix="/medications", tags=["medications"])
api_router.include_router(prescriptions.router, prefix="/prescriptions", tags=["prescriptions"])
api_router.include_router(clinical_notes.router, prefix="/clinical-notes", tags=["clinical-notes"])
api_router.include_router(import_export.router, tags=["import-export"])
