from datetime import date
from pydantic import BaseModel, field_validator


class PatientCreate(BaseModel):
    full_name: str
    email: str
    date_of_birth: date
    contact_number: str
    medical_notes: str | None = None

    @field_validator("contact_number")
    @classmethod
    def contact_number_length(cls, v: str) -> str:
        if not (7 <= len(v) <= 15):
            raise ValueError("Contact number must be 7–15 characters.")
        return v

    @field_validator("date_of_birth")
    @classmethod
    def dob_in_past(cls, v: date) -> date:
        if v >= date.today():
            raise ValueError("Date of birth must be in the past.")
        return v


class PatientUpdate(BaseModel):
    full_name: str | None = None
    contact_number: str | None = None
    medical_notes: str | None = None

    @field_validator("contact_number")
    @classmethod
    def contact_number_length(cls, v: str | None) -> str | None:
        if v is not None and not (7 <= len(v) <= 15):
            raise ValueError("Contact number must be 7–15 characters.")
        return v


class PatientDetail(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    date_of_birth: date
    contact_number: str
    medical_notes: str | None

    model_config = {"from_attributes": True}
