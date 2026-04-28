from pydantic import BaseModel
from typing import Optional
from datetime import date


class PatientBase(BaseModel):
    date_of_birth: Optional[date] = None
    blood_group: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    emergency_contact: Optional[str] = None


class PatientCreate(PatientBase):
    user_id: int


class PatientUpdate(PatientBase):
    pass


class PatientResponse(PatientBase):
    id: int
    user_id: int
    patient_name: Optional[str] = None

    class Config:
        from_attributes = True
