from datetime import date
from pydantic import BaseModel, field_validator


class DoctorResponse(BaseModel):
    id: int
    full_name: str
    specialization: str

    model_config = {"from_attributes": True}


class SlotResponse(BaseModel):
    id: int
    start_time: str
    is_available: bool

    model_config = {"from_attributes": True}


class SlotCreateRequest(BaseModel):
    slot_date: date
    start_times: list[str]

    @field_validator("start_times")
    @classmethod
    def validate_times(cls, v: list[str]) -> list[str]:
        for t in v:
            parts = t.split(":")
            if len(parts) != 2:
                raise ValueError(f"Invalid time format: {t}. Use HH:MM.")
            h, m = parts
            if not h.isdigit() or not m.isdigit():
                raise ValueError(f"Invalid time format: {t}.")
            if int(m) not in (0, 30):
                raise ValueError(f"Time {t} must be on a 30-minute boundary (minutes must be 00 or 30).")
        return v


class SlotCreateResponse(BaseModel):
    created: int
    skipped_duplicates: int
