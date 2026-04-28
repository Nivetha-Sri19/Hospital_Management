from routers.auth import router as auth_router
from routers.doctor import router as doctors_router
from routers.patient import router as patients_router
from routers.appointment import router as appointments_router
from routers.document import router as documents_router
from routers.websocket import router as websocket_router

__all__ = [
    "auth_router",
    "doctors_router", 
    "patients_router",
    "appointments_router",
    "documents_router",
    "websocket_router"
]
