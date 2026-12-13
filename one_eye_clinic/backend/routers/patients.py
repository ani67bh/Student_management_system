from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from dependencies import get_current_user, require_role
from models.appointment import Appointment
from models.doctor import Doctor
from models.patient import Patient
from models.user import User
from schemas.patient import PatientDetail, PatientUpdate

router = APIRouter()


@router.get("", response_model=list[PatientDetail])
def list_patients(
    name: str | None = Query(None),
    skip: int = 0,
    limit: int = 20,
    _: User = Depends(require_role("staff")),
    db: Session = Depends(get_db),
):
    q = db.query(Patient)
    if name:
        q = q.filter(Patient.full_name.ilike(f"%{name}%"))
    patients = q.offset(skip).limit(limit).all()
    return [_enrich(p, db) for p in patients]


@router.get("/{patient_id}", response_model=PatientDetail)
def get_patient(
    patient_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found.")

    if current_user.role == "doctor":
        doctor = db.query(Doctor).filter_by(user_id=current_user.id).first()
        has_appt = doctor and db.query(Appointment).filter_by(
            patient_id=patient_id, doctor_id=doctor.id
        ).first()
        if not has_appt:
            raise HTTPException(status_code=403, detail="You can only view patients with an appointment with you.")
    elif current_user.role != "staff":
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    return _enrich(patient, db)


@router.put("/{patient_id}", response_model=PatientDetail)
def update_patient(
    patient_id: int,
    payload: PatientUpdate,
    _: User = Depends(require_role("staff")),
    db: Session = Depends(get_db),
):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found.")

    if payload.full_name is not None:
        patient.full_name = payload.full_name
    if payload.contact_number is not None:
        patient.contact_number = payload.contact_number
    if payload.medical_notes is not None:
        patient.medical_notes = payload.medical_notes

    db.commit()
    db.refresh(patient)
    return _enrich(patient, db)


def _enrich(patient: Patient, db: Session) -> dict:
    user = db.get(User, patient.user_id)
    return {
        "id": patient.id,
        "user_id": patient.user_id,
        "full_name": patient.full_name,
        "email": user.email if user else "",
        "date_of_birth": patient.date_of_birth,
        "contact_number": patient.contact_number,
        "medical_notes": patient.medical_notes,
    }
