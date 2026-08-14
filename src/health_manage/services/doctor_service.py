from sqlalchemy import select
from sqlalchemy.orm import Session

from health_manage.models.doctors import Doctor
from health_manage.schemas.doctor import DoctorCreate


def get_doctors(db: Session):
    statement = select(Doctor)
    return db.scalars(statement).all()


def get_doctor(db: Session, doctor_id: int):
    return db.get(Doctor, doctor_id)


def create_doctor(db: Session, data: DoctorCreate):
    doctor = Doctor(
        name=data.name,
        specialization=data.specialization,
    )

    db.add(doctor)
    db.commit()
    db.refresh(doctor)

    return doctor