from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from dependencies import get_current_user
from models.doctor import Doctor
from models.user import User
from schemas.doctor import DoctorResponse, SlotResponse
from services.slot_service import get_available_slots

router = APIRouter()


@router.get("", response_model=list[DoctorResponse])
def list_doctors(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(Doctor).all()


@router.get("/{doctor_id}/slots", response_model=list[SlotResponse])
def get_slots(
    doctor_id: int,
    slot_date: date = Query(..., alias="date"),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_available_slots(doctor_id, slot_date, db)
