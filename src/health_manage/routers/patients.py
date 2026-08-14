from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from health_manage.database import get_db
from health_manage.schemas.patient import PatientCreate, PatientResponse
from health_manage.services.patient_service import (
    create_patient,
    get_patient,
    get_patients,
)

router = APIRouter(
    prefix="/patients",
    tags=["Patients"],
)


@router.get("", response_model=list[PatientResponse])
def get_all_patients(db: Session = Depends(get_db)):
    return get_patients(db)


@router.post(
    "",
    response_model=PatientResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_patient(
    patient: PatientCreate,
    db: Session = Depends(get_db),
):
    return create_patient(db, patient)


@router.get(
    "/{patient_id}",
    response_model=PatientResponse,
)
def get_patient_by_id(
    patient_id: int,
    db: Session = Depends(get_db),
):
    patient = get_patient(db, patient_id)

    if patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )

    return patient