from pydantic import BaseModel, EmailStr


class PatientCreate(BaseModel):
    name: str
    age: int
    email: EmailStr
    phone: str
    address: str


class PatientResponse(BaseModel):
    id: int
    name: str
    age: int
    email: EmailStr
    phone: str
    address: str

    model_config = {"from_attributes": True}