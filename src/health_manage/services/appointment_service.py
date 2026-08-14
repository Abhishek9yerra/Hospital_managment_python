from sqlalchemy import select
from sqlalchemy.orm import Session

from health_manage.models.appointments import Appointment
from health_manage.models.doctors import Doctor
from health_manage.models.patients import Patient
from health_manage.schemas.appointment import AppointmentCreate


def get_appointments(db: Session):
    statement = select(Appointment)
    return db.scalars(statement).all()


def get_appointment(db: Session, appointment_id: int):
    return db.get(Appointment, appointment_id)



def create_appointment(
    db: Session,
    appointment: AppointmentCreate,
):
    # Check patient exists
    patient = (
        db.query(Patient)
        .filter(Patient.id == appointment.patient_id)
        .first()
    )

    if patient is None:
        raise ValueError("Patient not found")

    # Check doctor exists
    doctor = (
        db.query(Doctor)
        .filter(Doctor.id == appointment.doctor_id)
        .first()
    )

    if doctor is None:
        raise ValueError("Doctor not found")

    # Create appointment
    new_appointment = Appointment(
        patient_id=appointment.patient_id,
        doctor_id=appointment.doctor_id,
        appointment_start=appointment.appointment_start,
        appointment_end=appointment.appointment_end,
    )

    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)

    return new_appointment