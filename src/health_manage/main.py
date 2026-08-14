from fastapi import FastAPI

from health_manage.database import init_db
from health_manage.routers import appointments, doctors, patients

app = FastAPI(
    title="Hospital Appointment API",
    version="1.0.0",
)


init_db()

app.include_router(patients.router)
app.include_router(doctors.router)
app.include_router(appointments.router)