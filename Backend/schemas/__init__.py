from schemas.user import UserCreate, UserLogin, UserResponse, Token, TokenData
from schemas.doctor import DoctorCreate, DoctorUpdate, DoctorResponse
from schemas.patient import PatientCreate, PatientUpdate, PatientResponse
from schemas.appointment import AppointmentCreate, AppointmentUpdate, AppointmentResponse
from schemas.document import DocumentResponse
from schemas.common import PaginatedResponse, MessageResponse
__all__ = [
    "UserCreate", "UserLogin", "UserResponse", "Token", "TokenData",
    "DoctorCreate", "DoctorUpdate", "DoctorResponse",
    "PatientCreate", "PatientUpdate", "PatientResponse",
    "AppointmentCreate", "AppointmentUpdate", "AppointmentResponse",
    "DocumentResponse",
    "PaginatedResponse", "MessageResponse"
]
