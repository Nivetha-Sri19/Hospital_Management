from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
import math

from database import get_db
from models import Patient, User, UserRole
from schemas import PatientUpdate, PatientResponse, PaginatedResponse
from services import get_current_user, require_role, get_cached, set_cached, get_cache_key

router = APIRouter(prefix="/api/patients", tags=["Patients"])


@router.get("", response_model=PaginatedResponse[PatientResponse])
async def list_patients(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DOCTOR))
):
    """List all patients (Admin and Doctor only)"""
    cache_key = get_cache_key("patients", page, page_size, search)
    cached_result = get_cached(cache_key)
    if cached_result:
        return cached_result
    
    query = db.query(Patient).join(User)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                User.full_name.ilike(search_term),
                User.email.ilike(search_term),
                Patient.phone.ilike(search_term)
            )
        )
    
    total = query.count()
    total_pages = math.ceil(total / page_size)
    
    offset = (page - 1) * page_size
    patients = query.offset(offset).limit(page_size).all()
    
    items = []
    for patient in patients:
        patient_dict = {
            "id": patient.id,
            "user_id": patient.user_id,
            "date_of_birth": patient.date_of_birth,
            "blood_group": patient.blood_group,
            "address": patient.address,
            "phone": patient.phone,
            "emergency_contact": patient.emergency_contact,
            "patient_name": patient.user.full_name if patient.user else None
        }
        items.append(PatientResponse(**patient_dict))
    
    result = PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )
    
    set_cached(cache_key, result)
    return result


@router.get("/me", response_model=PatientResponse)
async def get_my_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current patient's profile"""
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")
    
    return PatientResponse(
        id=patient.id,
        user_id=patient.user_id,
        date_of_birth=patient.date_of_birth,
        blood_group=patient.blood_group,
        address=patient.address,
        phone=patient.phone,
        emergency_contact=patient.emergency_contact,
        patient_name=current_user.full_name
    )


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get patient by ID"""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Patients can only view their own profile, doctors and admins can view any
    if current_user.role == UserRole.PATIENT and patient.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this profile")
    
    return PatientResponse(
        id=patient.id,
        user_id=patient.user_id,
        date_of_birth=patient.date_of_birth,
        blood_group=patient.blood_group,
        address=patient.address,
        phone=patient.phone,
        emergency_contact=patient.emergency_contact,
        patient_name=patient.user.full_name if patient.user else None
    )


@router.put("/me", response_model=PatientResponse)
async def update_my_profile(
    patient_data: PatientUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update current patient's profile"""
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")
    
    update_data = patient_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(patient, field, value)
    
    db.commit()
    db.refresh(patient)
    
    return PatientResponse(
        id=patient.id,
        user_id=patient.user_id,
        date_of_birth=patient.date_of_birth,
        blood_group=patient.blood_group,
        address=patient.address,
        phone=patient.phone,
        emergency_contact=patient.emergency_contact,
        patient_name=current_user.full_name
    )
