from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from dependencies import get_current_user
from models.user import User
from models.patient import Patient
from schemas.auth import (
    LoginRequest,
    LoginResponse,
    PatientRegisterRequest,
    PatientRegisterResponse,
    UserResponse,
)
from services.auth_service import create_access_token, hash_password, verify_password

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is inactive.")

    full_name = _get_full_name(user, db)
    token = create_access_token(user.id, user.email, user.role)
    return LoginResponse(access_token=token, token_type="bearer", role=user.role, user_id=user.id, full_name=full_name)


@router.post("/register", response_model=PatientRegisterResponse, status_code=201)
def register(payload: PatientRegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter_by(email=payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered.")
    if payload.date_of_birth >= date.today():
        raise HTTPException(status_code=422, detail="Date of birth must be in the past.")

    user = User(email=payload.email, password_hash=hash_password(payload.password), role="patient")
    db.add(user)
    db.flush()
    patient = Patient(
        user_id=user.id,
        full_name=payload.full_name,
        date_of_birth=payload.date_of_birth,
        contact_number=payload.contact_number,
    )
    db.add(patient)
    db.commit()
    db.refresh(user)
    return PatientRegisterResponse(id=user.id, email=user.email, role=user.role, full_name=patient.full_name)


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    full_name = _get_full_name(current_user, db)
    return UserResponse(id=current_user.id, email=current_user.email, role=current_user.role, full_name=full_name)


def _get_full_name(user: User, db: Session) -> str:
    if user.role == "patient":
        p = db.query(Patient).filter_by(user_id=user.id).first()
        return p.full_name if p else user.email
    if user.role == "doctor":
        from models.doctor import Doctor
        d = db.query(Doctor).filter_by(user_id=user.id).first()
        return d.full_name if d else user.email
    if user.role == "staff":
        from models.staff import Staff
        s = db.query(Staff).filter_by(user_id=user.id).first()
        return s.full_name if s else user.email
    return user.email
