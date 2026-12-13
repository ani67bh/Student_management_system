from datetime import date
from pydantic import BaseModel, EmailStr, field_validator


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    role: str
    user_id: int
    full_name: str


class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    full_name: str


class PatientRegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    date_of_birth: date
    contact_number: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return v

    @field_validator("contact_number")
    @classmethod
    def contact_number_length(cls, v: str) -> str:
        if not (7 <= len(v) <= 15):
            raise ValueError("Contact number must be 7–15 characters.")
        return v

    @field_validator("full_name")
    @classmethod
    def full_name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Full name cannot be blank.")
        return v.strip()


class PatientRegisterResponse(BaseModel):
    id: int
    email: str
    role: str
    full_name: str
