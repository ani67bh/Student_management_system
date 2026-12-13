from sqlalchemy import Boolean, Column, Date, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship
from database import Base


class TimeSlot(Base):
    __tablename__ = "time_slots"
    __table_args__ = (
        UniqueConstraint("doctor_id", "slot_date", "start_time", name="uq_slot_per_doctor"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)
    slot_date = Column(Date, nullable=False)
    start_time = Column(String(5), nullable=False)
    is_available = Column(Boolean, nullable=False, default=True)

    doctor = relationship("Doctor", back_populates="time_slots")
    appointment = relationship("Appointment", back_populates="timeslot", uselist=False)
