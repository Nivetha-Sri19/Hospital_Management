from pydantic import BaseModel
from typing import Optional


class DoctorBase(BaseModel):
    specialization: str
    license_number: str
    experience_years: int = 0
    bio: Optional[str] = None
    consultation_fee: int = 0


class DoctorCreate(DoctorBase):
    user_id: int


class DoctorUpdate(BaseModel):
    specialization: Optional[str] = None
    experience_years: Optional[int] = None
    bio: Optional[str] = None
    consultation_fee: Optional[int] = None


class DoctorResponse(DoctorBase):
    id: int
    user_id: int
    doctor_name: Optional[str] = None

    class Config:
        from_attributes = True
