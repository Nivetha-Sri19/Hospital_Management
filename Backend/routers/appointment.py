from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import Optional
from datetime import datetime
import math

from database import get_db
from models import Appointment, AppointmentStatus, Patient, Doctor, User, UserRole
from schemas import AppointmentCreate, AppointmentUpdate, AppointmentResponse, PaginatedResponse
from services import (
    get_current_user, require_role,
    notify_new_appointment, notify_appointment_status_change
)

router = APIRouter(prefix="/api/appointments", tags=["Appointments"])


@router.get("", response_model=PaginatedResponse[AppointmentResponse])
async def list_appointments(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status_filter: Optional[AppointmentStatus] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List appointments for current user"""
    query = db.query(Appointment)
    
    # Filter based on role
    if current_user.role == UserRole.PATIENT:
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if patient:
            query = query.filter(Appointment.patient_id == patient.id)
        else:
            return PaginatedResponse(items=[], total=0, page=page, page_size=page_size, total_pages=0)
    elif current_user.role == UserRole.DOCTOR:
        doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
        if doctor:
            query = query.filter(Appointment.doctor_id == doctor.id)
        else:
            return PaginatedResponse(items=[], total=0, page=page, page_size=page_size, total_pages=0)
    # Admin sees all
    
    # Apply filters
    if status_filter:
        query = query.filter(Appointment.status == status_filter)
    if from_date:
        query = query.filter(Appointment.scheduled_time >= from_date)
    if to_date:
        query = query.filter(Appointment.scheduled_time <= to_date)
    
    # Order by scheduled time
    query = query.order_by(Appointment.scheduled_time.desc())
    
    total = query.count()
    total_pages = math.ceil(total / page_size) if total > 0 else 0
    
    offset = (page - 1) * page_size
    appointments = query.offset(offset).limit(page_size).all()
    
    items = []
    for apt in appointments:
        doctor_name = apt.doctor.user.full_name if apt.doctor and apt.doctor.user else None
        patient_name = apt.patient.user.full_name if apt.patient and apt.patient.user else None
        
        items.append(AppointmentResponse(
            id=apt.id,
            patient_id=apt.patient_id,
            doctor_id=apt.doctor_id,
            scheduled_time=apt.scheduled_time,
            status=apt.status,
            reason=apt.reason,
            notes=apt.notes,
            created_at=apt.created_at,
            doctor_name=doctor_name,
            patient_name=patient_name
        ))
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.post("", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
async def create_appointment(
    appointment_data: AppointmentCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Book a new appointment"""
    # Get patient profile
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=400, detail="Patient profile not found")
    
    # Verify doctor exists
    doctor = db.query(Doctor).filter(Doctor.id == appointment_data.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # Check for scheduling conflicts
    conflict = db.query(Appointment).filter(
        and_(
            Appointment.doctor_id == appointment_data.doctor_id,
            Appointment.scheduled_time == appointment_data.scheduled_time,
            Appointment.status.not_in([AppointmentStatus.CANCELLED])
        )
    ).first()
    
    if conflict:
        raise HTTPException(status_code=409, detail="Time slot already booked")
    
    # Create appointment
    appointment = Appointment(
        patient_id=patient.id,
        doctor_id=appointment_data.doctor_id,
        scheduled_time=appointment_data.scheduled_time,
        reason=appointment_data.reason
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    
    # Notify doctor in background
    background_tasks.add_task(
        notify_new_appointment,
        appointment,
        doctor.user_id,
        current_user.full_name
    )
    
    return AppointmentResponse(
        id=appointment.id,
        patient_id=appointment.patient_id,
        doctor_id=appointment.doctor_id,
        scheduled_time=appointment.scheduled_time,
        status=appointment.status,
        reason=appointment.reason,
        notes=appointment.notes,
        created_at=appointment.created_at,
        doctor_name=doctor.user.full_name,
        patient_name=current_user.full_name
    )


@router.put("/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: int,
    appointment_data: AppointmentUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update appointment (reschedule, change status, add notes)"""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Check permissions
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
    
    is_patient = patient and appointment.patient_id == patient.id
    is_doctor = doctor and appointment.doctor_id == doctor.id
    is_admin = current_user.role == UserRole.ADMIN
    
    if not (is_patient or is_doctor or is_admin):
        raise HTTPException(status_code=403, detail="Not authorized to modify this appointment")
    
    old_status = appointment.status
    update_data = appointment_data.model_dump(exclude_unset=True)
    
    # Patients can only cancel or reschedule
    if is_patient and not is_admin:
        allowed_fields = {"scheduled_time", "reason"}
        if appointment_data.status and appointment_data.status != AppointmentStatus.CANCELLED:
            raise HTTPException(status_code=403, detail="Patients can only cancel appointments")
        if appointment_data.status == AppointmentStatus.CANCELLED:
            allowed_fields.add("status")
        update_data = {k: v for k, v in update_data.items() if k in allowed_fields}
    
    for field, value in update_data.items():
        setattr(appointment, field, value)
    
    db.commit()
    db.refresh(appointment)
    
    # Notify on status change
    if "status" in update_data and old_status != appointment.status:
        patient_user = appointment.patient.user
        doctor_user = appointment.doctor.user
        
        background_tasks.add_task(
            notify_appointment_status_change,
            appointment,
            patient_user.id,
            doctor_user.full_name,
            old_status.value,
            appointment.status.value
        )
    
    return AppointmentResponse(
        id=appointment.id,
        patient_id=appointment.patient_id,
        doctor_id=appointment.doctor_id,
        scheduled_time=appointment.scheduled_time,
        status=appointment.status,
        reason=appointment.reason,
        notes=appointment.notes,
        created_at=appointment.created_at,
        doctor_name=appointment.doctor.user.full_name if appointment.doctor else None,
        patient_name=appointment.patient.user.full_name if appointment.patient else None
    )


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get appointment details"""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Check access
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
    
    is_patient = patient and appointment.patient_id == patient.id
    is_doctor = doctor and appointment.doctor_id == doctor.id
    is_admin = current_user.role == UserRole.ADMIN
    
    if not (is_patient or is_doctor or is_admin):
        raise HTTPException(status_code=403, detail="Not authorized to view this appointment")
    
    return AppointmentResponse(
        id=appointment.id,
        patient_id=appointment.patient_id,
        doctor_id=appointment.doctor_id,
        scheduled_time=appointment.scheduled_time,
        status=appointment.status,
        reason=appointment.reason,
        notes=appointment.notes,
        created_at=appointment.created_at,
        doctor_name=appointment.doctor.user.full_name if appointment.doctor else None,
        patient_name=appointment.patient.user.full_name if appointment.patient else None
    )
