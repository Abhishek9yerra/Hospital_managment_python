from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pydantic import BaseModel

from health_manage.database import SessionLocal
from health_manage.main import app
from health_manage.schemas.appointment import AppointmentCreate
from health_manage.schemas.doctor import DoctorCreate
from health_manage.schemas.patient import PatientCreate
from health_manage.services.appointment_service import (
    create_appointment as service_create_appointment,
)
from health_manage.services.doctor_service import (
    create_doctor as service_create_doctor,
)
from health_manage.services.doctor_service import (
    get_doctor as service_get_doctor,
)
from health_manage.services.doctor_service import (
    get_doctors as service_get_doctors,
)
from health_manage.services.patient_service import (
    create_patient as service_create_patient,
)
from health_manage.services.patient_service import (
    get_patient as service_get_patient,
)
from health_manage.services.patient_service import (
    get_patients as service_get_patients,
)

client = TestClient(app)



class DoctorResponse(BaseModel):
    id: int
    name: str
    specialization: str
    email: str | None = None

    class Config:
        from_attributes = True

def test_get_patients():
    response = client.get("/patients")

    assert response.status_code == 200
    assert isinstance(response.json(), list)




def create_patient():
    email = f"john_{uuid4().hex}@example.com"

    response = client.post(
        "/patients",
        json={
            "name": "John Patient",
            "age": 30,
            "email": email,
            "phone": "9876543210",
            "address": "123 Main Street",
        },
    )

    assert response.status_code in (200, 201)

    return response.json()["id"]

def create_doctor():
    response = client.post(
        "/doctors",
        json={
            "name": "Dr. Appointment",
            "specialization": "Cardiology",
        },
    )

    assert response.status_code in (200, 201)

    return response.json()["id"]


def test_create_appointment():
    patient_id = create_patient()
    doctor_id = create_doctor()

    response = client.post(
        "/appointments",
        json={
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": "2026-08-20T10:00:00",
            "appointment_end": "2026-08-20T11:00:00",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["patient_id"] == patient_id
    assert data["doctor_id"] == doctor_id
    assert "id" in data


def test_get_appointments():
    response = client.get("/appointments")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_appointment_by_id():
    patient_id = create_patient()
    doctor_id = create_doctor()

    create_response = client.post(
        "/appointments",
        json={
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_start": "2026-08-21T10:00:00",
            "appointment_end": "2026-08-21T11:00:00",
        },
    )

    assert create_response.status_code == 201

    appointment_id = create_response.json()["id"]

    response = client.get(f"/appointments/{appointment_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == appointment_id
    assert data["patient_id"] == patient_id
    assert data["doctor_id"] == doctor_id


def test_get_appointment_not_found():
    response = client.get("/appointments/999999")

    assert response.status_code == 404


def test_create_appointment_invalid_patient():
    doctor_id = create_doctor()

    response = client.post(
        "/appointments",
        json={
            "patient_id": 999999,
            "doctor_id": doctor_id,
            "appointment_start": "2026-08-22T10:00:00",
            "appointment_end": "2026-08-22T11:00:00",
        },
    )

    assert response.status_code in (400, 404)


def test_create_appointment_invalid_doctor():
    patient_id = create_patient()

    response = client.post(
        "/appointments",
        json={
            "patient_id": patient_id,
            "doctor_id": 999999,
            "appointment_start": "2026-08-22T10:00:00",
            "appointment_end": "2026-08-22T11:00:00",
        },
    )

    assert response.status_code in (400, 404)


def test_patient_service_helpers():
    db = SessionLocal()
    try:
        email = f"service_patient_{uuid4().hex}@example.com"
        patient = service_create_patient(
            db,
            PatientCreate(
                name="Service Patient",
                age=35,
                email=email,
                phone="1234567890",
                address="456 Service Avenue",
            ),
        )

        assert patient.id is not None
        assert service_get_patient(db, patient.id).id == patient.id
        assert any(item.id == patient.id for item in service_get_patients(db))
    finally:
        db.close()


def test_doctor_service_helpers():
    db = SessionLocal()
    try:
        doctor = service_create_doctor(
            db,
            DoctorCreate(
                name="Service Doctor",
                specialization="Neurology",
            ),
        )

        assert doctor.id is not None
        assert service_get_doctor(db, doctor.id).id == doctor.id
        assert any(item.id == doctor.id for item in service_get_doctors(db))
    finally:
        db.close()


def test_appointment_service_validation_errors():
    db = SessionLocal()
    try:
        with pytest.raises(ValueError, match="Patient not found"):
            service_create_appointment(
                db,
                AppointmentCreate(
                    patient_id=999999,
                    doctor_id=1,
                    appointment_start="2026-08-10T09:00:00",
                    appointment_end="2026-08-10T10:00:00",
                ),
            )

        patient = service_create_patient(
            db,
            PatientCreate(
                name="Appointment Patient",
                age=40,
                email=f"appt_patient_{uuid4().hex}@example.com",
                phone="1112223333",
                address="789 Appointment Road",
            ),
        )
        doctor = service_create_doctor(
            db,
            DoctorCreate(
                name="Appointment Doctor",
                specialization="Cardiology",
            ),
        )

        with pytest.raises(ValueError, match="Doctor not found"):
            service_create_appointment(
                db,
                AppointmentCreate(
                    patient_id=patient.id,
                    doctor_id=999999,
                    appointment_start="2026-08-10T09:00:00",
                    appointment_end="2026-08-10T10:00:00",
                ),
            )

        created = service_create_appointment(
            db,
            AppointmentCreate(
                patient_id=patient.id,
                doctor_id=doctor.id,
                appointment_start="2026-08-11T09:00:00",
                appointment_end="2026-08-11T10:00:00",
            ),
        )

        assert created.id is not None
        assert created.patient_id == patient.id
        assert created.doctor_id == doctor.id
    finally:
        db.close()


def test_patient_router_not_found():
    response = client.get("/patients/999999")
    assert response.status_code == 404


def test_doctor_router_not_found():
    response = client.get("/doctors/999999")
    assert response.status_code == 404


def test_appointment_router_value_error():
    response = client.post(
        "/appointments",
        json={
            "patient_id": 999999,
            "doctor_id": 1,
            "appointment_start": "2026-08-23T10:00:00",
            "appointment_end": "2026-08-23T11:00:00",
        },
    )
    assert response.status_code == 400
    assert "Patient not found" in response.json()["detail"]