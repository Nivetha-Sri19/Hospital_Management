from services.websocket_manager import manager
from models import Appointment, User
import logging

logger = logging.getLogger(__name__)


async def notify_new_appointment(appointment: Appointment, doctor_user_id: int, patient_name: str):
    """Notify doctor about new appointment"""
    message = {
        "type": "NEW_APPOINTMENT",
        "data": {
            "appointment_id": appointment.id,
            "patient_name": patient_name,
            "scheduled_time": appointment.scheduled_time.isoformat(),
            "reason": appointment.reason,
            "message": f"New appointment booked by {patient_name}"
        }
    }
    await manager.send_personal_message(message, doctor_user_id)
    logger.info(f"Notified doctor {doctor_user_id} about new appointment {appointment.id}")


async def notify_appointment_status_change(
    appointment: Appointment, 
    patient_user_id: int,
    doctor_name: str,
    old_status: str,
    new_status: str
):
    """Notify patient about appointment status change"""
    message = {
        "type": "APPOINTMENT_STATUS_CHANGED",
        "data": {
            "appointment_id": appointment.id,
            "doctor_name": doctor_name,
            "old_status": old_status,
            "new_status": new_status,
            "scheduled_time": appointment.scheduled_time.isoformat(),
            "message": f"Your appointment with Dr. {doctor_name} is now {new_status}"
        }
    }
    await manager.send_personal_message(message, patient_user_id)
    logger.info(f"Notified patient {patient_user_id} about status change for appointment {appointment.id}")


async def notify_appointment_cancelled(
    appointment_id: int,
    user_id: int,
    cancelled_by: str,
    reason: str = None
):
    """Notify user about appointment cancellation"""
    message = {
        "type": "APPOINTMENT_CANCELLED",
        "data": {
            "appointment_id": appointment_id,
            "cancelled_by": cancelled_by,
            "reason": reason,
            "message": f"Appointment cancelled by {cancelled_by}"
        }
    }
    await manager.send_personal_message(message, user_id)
