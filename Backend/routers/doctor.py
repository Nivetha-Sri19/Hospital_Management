from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
import math

from database import get_db
from models import Doctor, User, UserRole
from schemas import DoctorCreate, DoctorUpdate, DoctorResponse, PaginatedResponse
from services import get_current_user, require_role, get_cached, set_cached, get_cache_key

router = APIRouter(prefix="/api/doctors", tags=["Doctors"])


@router.get("", response_model=PaginatedResponse[DoctorResponse])
async def list_doctors(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    specialization: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all doctors with pagination, search, and filtering"""
    # Check cache
    cache_key = get_cache_key("doctors", page, page_size, search, specialization)
    cached_result = get_cached(cache_key)
    if cached_result:
        return cached_result
    
    query = db.query(Doctor).join(User)
    
    # Search filter
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                User.full_name.ilike(search_term),
                Doctor.specialization.ilike(search_term),
                Doctor.bio.ilike(search_term)
            )
        )
    
    # Specialization filter
    if specialization:
        query = query.filter(Doctor.specialization.ilike(f"%{specialization}%"))
    
    # Get total count
    total = query.count()
    total_pages = math.ceil(total / page_size)
    
    # Pagination
    offset = (page - 1) * page_size
    doctors = query.offset(offset).limit(page_size).all()
    
    # Add doctor names from user relationship
    items = []
    for doctor in doctors:
        doctor_dict = {
            "id": doctor.id,
            "user_id": doctor.user_id,
            "specialization": doctor.specialization,
            "license_number": doctor.license_number,
            "experience_years": doctor.experience_years,
            "bio": doctor.bio,
            "consultation_fee": doctor.consultation_fee,
            "doctor_name": doctor.user.full_name if doctor.user else None
        }
        items.append(DoctorResponse(**doctor_dict))
    
    result = PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )
    
    # Cache result
    set_cached(cache_key, result)
    
    return result


@router.get("/{doctor_id}", response_model=DoctorResponse)
async def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    """Get doctor by ID"""
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    return DoctorResponse(
        id=doctor.id,
        user_id=doctor.user_id,
        specialization=doctor.specialization,
        license_number=doctor.license_number,
        experience_years=doctor.experience_years,
        bio=doctor.bio,
        consultation_fee=doctor.consultation_fee,
        doctor_name=doctor.user.full_name if doctor.user else None
    )


@router.post("", response_model=DoctorResponse, status_code=status.HTTP_201_CREATED)
async def create_doctor_profile(
    doctor_data: DoctorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """Create doctor profile (Admin only)"""
    # Check if user exists and is a doctor
    user = db.query(User).filter(User.id == doctor_data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.role != UserRole.DOCTOR:
        raise HTTPException(status_code=400, detail="User is not registered as a doctor")
    
    # Check if profile already exists
    existing = db.query(Doctor).filter(Doctor.user_id == doctor_data.user_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Doctor profile already exists")
    
    # Check license number uniqueness
    license_exists = db.query(Doctor).filter(Doctor.license_number == doctor_data.license_number).first()
    if license_exists:
        raise HTTPException(status_code=400, detail="License number already registered")
    
    doctor = Doctor(**doctor_data.model_dump())
    db.add(doctor)
    db.commit()
    db.refresh(doctor)
    
    return DoctorResponse(
        id=doctor.id,
        user_id=doctor.user_id,
        specialization=doctor.specialization,
        license_number=doctor.license_number,
        experience_years=doctor.experience_years,
        bio=doctor.bio,
        consultation_fee=doctor.consultation_fee,
        doctor_name=user.full_name
    )


@router.put("/{doctor_id}", response_model=DoctorResponse)
async def update_doctor(
    doctor_id: int,
    doctor_data: DoctorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update doctor profile (Doctor or Admin)"""
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # Only the doctor themselves or admin can update
    if current_user.role != UserRole.ADMIN and doctor.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this profile")
    
    update_data = doctor_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(doctor, field, value)
    
    db.commit()
    db.refresh(doctor)
    
    return DoctorResponse(
        id=doctor.id,
        user_id=doctor.user_id,
        specialization=doctor.specialization,
        license_number=doctor.license_number,
        experience_years=doctor.experience_years,
        bio=doctor.bio,
        consultation_fee=doctor.consultation_fee,
        doctor_name=doctor.user.full_name if doctor.user else None
    )
