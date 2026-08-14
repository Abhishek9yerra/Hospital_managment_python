from sqlalchemy import select
from sqlalchemy.orm import Session

from health_manage.models.patients import Patient
from health_manage.schemas.patient import PatientCreate


def get_patients(db: Session):
    statement = select(Patient)
    return db.scalars(statement).all()


def get_patient(db: Session, patient_id: int):
    return db.get(Patient, patient_id)


def create_patient(
    db: Session,
    data: PatientCreate,
):
    patient = Patient(
        name=data.name,
        age=data.age,
        email=data.email,
        phone=data.phone,
        address=data.address,
    )

    db.add(patient)
    db.commit()
    db.refresh(patient)

    return patient