from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from models.appointment import Appointment
from models.timeslot import TimeSlot
from services.slot_service import mark_slot_booked, release_slot

CANCEL_CUTOFF_HOURS = 2


def book_appointment(patient_id: int, timeslot_id: int, db: Session) -> Appointment:
    slot = db.get(TimeSlot, timeslot_id)
    if not slot:
        raise HTTPException(status_code=404, detail="Time slot not found.")
    if not slot.is_available:
        raise HTTPException(status_code=409, detail="This time slot is already booked.")

    appt = Appointment(patient_id=patient_id, doctor_id=slot.doctor_id, timeslot_id=timeslot_id)
    db.add(appt)
    mark_slot_booked(timeslot_id, db)
    db.commit()
    db.refresh(appt)
    return appt


def cancel_appointment(appointment_id: int, actor_role: str, db: Session) -> Appointment:
    appt = db.get(Appointment, appointment_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found.")
    if appt.status != "scheduled":
        raise HTTPException(status_code=409, detail=f"Cannot cancel an appointment with status '{appt.status}'.")

    if actor_role == "patient":
        slot = db.get(TimeSlot, appt.timeslot_id)
        if slot:
            slot_dt_str = f"{slot.slot_date} {slot.start_time}"
            slot_dt = datetime.strptime(slot_dt_str, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            cutoff = datetime.now(timezone.utc) + timedelta(hours=CANCEL_CUTOFF_HOURS)
            if slot_dt <= cutoff:
                raise HTTPException(
                    status_code=422,
                    detail=f"Patients cannot cancel within {CANCEL_CUTOFF_HOURS} hours of the appointment.",
                )

    appt.status = "cancelled"
    appt.cancelled_at = datetime.now(timezone.utc)
    release_slot(appt.timeslot_id, db)
    db.commit()
    db.refresh(appt)
    return appt


def complete_appointment(appointment_id: int, doctor_user_id: int, db: Session) -> Appointment:
    appt = db.get(Appointment, appointment_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found.")

    from models.doctor import Doctor
    doctor = db.query(Doctor).filter_by(user_id=doctor_user_id).first()
    if not doctor or appt.doctor_id != doctor.id:
        raise HTTPException(status_code=403, detail="You can only complete your own appointments.")
    if appt.status != "scheduled":
        raise HTTPException(status_code=409, detail=f"Cannot complete an appointment with status '{appt.status}'.")

    appt.status = "completed"
    appt.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(appt)
    return appt
