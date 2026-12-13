from datetime import date, datetime
from pydantic import BaseModel


from typing import Optional

class AppointmentCreate(BaseModel):
    patient_id: Optional[int] = None
    timeslot_id: int


class AppointmentPatientSummary(BaseModel):
    id: int
    full_name: str

    model_config = {"from_attributes": True}


class AppointmentDoctorSummary(BaseModel):
    id: int
    full_name: str

    model_config = {"from_attributes": True}


class AppointmentResponse(BaseModel):
    id: int
    patient: AppointmentPatientSummary
    doctor: AppointmentDoctorSummary
    slot_date: date
    start_time: str
    status: str
    booked_at: datetime

    model_config = {"from_attributes": True}
