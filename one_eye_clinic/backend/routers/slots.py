from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from dependencies import require_role
from models.doctor import Doctor
from models.timeslot import TimeSlot
from models.user import User
from schemas.doctor import SlotCreateRequest, SlotCreateResponse
from services.slot_service import create_slots

router = APIRouter()


@router.post("/{doctor_id}/slots", response_model=SlotCreateResponse, status_code=201)
def add_slots(
    doctor_id: int,
    payload: SlotCreateRequest,
    current_user: User = Depends(require_role("staff")),
    db: Session = Depends(get_db),
):
    if not db.get(Doctor, doctor_id):
        raise HTTPException(status_code=404, detail="Doctor not found.")
    if payload.slot_date < date.today():
        raise HTTPException(status_code=400, detail="Cannot create slots in the past.")

    created, skipped = create_slots(doctor_id, payload.slot_date, payload.start_times, db)
    db.commit()
    return SlotCreateResponse(created=created, skipped_duplicates=skipped)


@router.delete("/{doctor_id}/slots/{slot_id}", status_code=204)
def delete_slot(
    doctor_id: int,
    slot_id: int,
    _: User = Depends(require_role("staff")),
    db: Session = Depends(get_db),
):
    slot = db.get(TimeSlot, slot_id)
    if not slot or slot.doctor_id != doctor_id:
        raise HTTPException(status_code=404, detail="Slot not found.")
    if not slot.is_available:
        raise HTTPException(status_code=409, detail="Cannot delete a booked slot.")
    db.delete(slot)
    db.commit()
