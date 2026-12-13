from datetime import date
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from models.timeslot import TimeSlot


def get_available_slots(doctor_id: int, slot_date: date, db: Session) -> list[TimeSlot]:
    return db.query(TimeSlot).filter_by(doctor_id=doctor_id, slot_date=slot_date).all()


def mark_slot_booked(slot_id: int, db: Session) -> None:
    slot = db.get(TimeSlot, slot_id)
    if slot:
        slot.is_available = False


def release_slot(slot_id: int, db: Session) -> None:
    slot = db.get(TimeSlot, slot_id)
    if slot:
        slot.is_available = True


def create_slots(doctor_id: int, slot_date: date, start_times: list[str], db: Session) -> tuple[int, int]:
    created = 0
    skipped = 0
    for start_time in start_times:
        slot = TimeSlot(doctor_id=doctor_id, slot_date=slot_date, start_time=start_time)
        db.add(slot)
        try:
            db.flush()
            created += 1
        except IntegrityError:
            db.rollback()
            skipped += 1
    return created, skipped
