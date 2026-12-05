"""
Student Management System — with JWT Authentication

Endpoints:
    POST   /auth/login             — login, returns JWT token
    POST   /auth/register          — create user (admin only)
    GET    /students               — list (filters: course, min_age, max_age, skip, limit)
    GET    /students/{id}          — single student
    GET    /students/search?name=  — partial name match
    GET    /students/stats         — total, avg age, per course/gender/city
    POST   /students               — create (201)
    PUT    /students/{id}          — update
    DELETE /students/{id}          — delete one
    DELETE /students               — delete all

Default users:
    admin   / admin123   (role: admin)
    teacher / teacher123 (role: user)
"""

import json
import os
from datetime import datetime, timedelta
from typing import Literal, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.hash import sha256_crypt
from pydantic import BaseModel, Field

app = FastAPI(title="Student Management System")

SECRET_KEY = "sms-jwt-secret-key-2024"
ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 8

DATA_FILE = "students.json"
USERS_FILE = "users.json"
security = HTTPBearer()


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class Student(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=1)
    age: int = Field(gt=17)
    course: str = Field(min_length=1)
    email: str = Field(pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")
    contact: str = Field(min_length=7, max_length=15)
    city: str = Field(min_length=1)
    gender: Literal["Male", "Female", "Other"]


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    role: Literal["admin", "user"] = "user"


# ---------------------------------------------------------------------------
# User helpers
# ---------------------------------------------------------------------------

def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE) as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


def find_user(username: str):
    for u in load_users():
        if u["username"] == username:
            return u
    return None


# ---------------------------------------------------------------------------
# JWT helpers
# ---------------------------------------------------------------------------

def create_token(username: str, role: str) -> str:
    expire = datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS)
    return jwt.encode(
        {"sub": username, "role": role, "exp": expire},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        role = payload.get("role")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"username": username, "role": role}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def require_admin(current_user=Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


# ---------------------------------------------------------------------------
# Student helpers
# ---------------------------------------------------------------------------

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def find_index(data, student_id):
    for i in range(len(data)):
        if data[i]["id"] == student_id:
            return i
    return None


def check_student(data, student, student_id):
    if student.name.strip() == "":
        raise HTTPException(status_code=400, detail="Name cannot be blank")
    if student.course.strip() == "":
        raise HTTPException(status_code=400, detail="Course cannot be blank")
    if student.city.strip() == "":
        raise HTTPException(status_code=400, detail="City cannot be blank")
    if student.contact.strip() == "":
        raise HTTPException(status_code=400, detail="Contact cannot be blank")
    for s in data:
        if s["email"].lower() == student.email.lower() and s["id"] != student_id:
            raise HTTPException(status_code=400, detail="Email already registered")


# ---------------------------------------------------------------------------
# Auth endpoints
# ---------------------------------------------------------------------------

@app.get("/")
def home():
    return {"message": "Student Management API is running. Visit /docs"}


@app.post("/auth/login")
def login(body: LoginRequest):
    user = find_user(body.username)
    if not user or not sha256_crypt.verify(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token = create_token(user["username"], user["role"])
    return {"access_token": token, "token_type": "bearer", "role": user["role"]}


@app.post("/auth/register", status_code=201)
def register(body: RegisterRequest, _=Depends(require_admin)):
    if find_user(body.username):
        raise HTTPException(status_code=400, detail="Username already exists")
    users = load_users()
    new_id = max((u["id"] for u in users), default=0) + 1
    users.append({
        "id": new_id,
        "username": body.username,
        "password_hash": sha256_crypt.hash(body.password),
        "role": body.role,
    })
    save_users(users)
    return {"message": f"User '{body.username}' created with role '{body.role}'"}


# ---------------------------------------------------------------------------
# Student endpoints (all protected)
# ---------------------------------------------------------------------------

@app.post("/students", status_code=201)
def add_student(student: Student, _=Depends(get_current_user)):
    data = load_data()
    if find_index(data, student.id) is not None:
        raise HTTPException(status_code=400, detail="Student with this ID already exists")
    check_student(data, student, student.id)
    data.append(student.model_dump())
    save_data(data)
    return {"message": "Student added successfully", "student": student}


@app.get("/students")
def get_all_students(
    course: str = "",
    min_age: int = 0,
    max_age: int = 150,
    skip: int = 0,
    limit: int = 100,
    _=Depends(get_current_user),
):
    if skip < 0 or limit < 1:
        raise HTTPException(status_code=400, detail="skip must be >= 0 and limit must be >= 1")
    data = load_data()
    result = [
        s for s in data
        if (course == "" or s["course"].lower() == course.lower())
        and min_age <= s["age"] <= max_age
    ]
    return result[skip: skip + limit]


@app.get("/students/search")
def search_students(name: str, _=Depends(get_current_user)):
    if name.strip() == "":
        raise HTTPException(status_code=400, detail="Please give a name to search for")
    data = load_data()
    return [s for s in data if name.lower() in s["name"].lower()]


@app.get("/students/stats")
def get_stats(_=Depends(get_current_user)):
    data = load_data()
    total = len(data)
    course_counts, gender_counts, city_counts = {}, {}, {}
    total_age = 0
    for s in data:
        total_age += s["age"]
        course_counts[s["course"]] = course_counts.get(s["course"], 0) + 1
        gender_counts[s.get("gender", "Other")] = gender_counts.get(s.get("gender", "Other"), 0) + 1
        city_counts[s.get("city", "Unknown")] = city_counts.get(s.get("city", "Unknown"), 0) + 1
    return {
        "total_students": total,
        "average_age": round(total_age / total, 2) if total else 0,
        "students_per_course": course_counts,
        "students_per_gender": gender_counts,
        "students_per_city": city_counts,
    }


@app.get("/students/{student_id}")
def get_student(student_id: int, _=Depends(get_current_user)):
    data = load_data()
    index = find_index(data, student_id)
    if index is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return data[index]


@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student, _=Depends(get_current_user)):
    data = load_data()
    index = find_index(data, student_id)
    if index is None:
        raise HTTPException(status_code=404, detail="Student not found")
    check_student(data, student, student_id)
    updated = student.model_dump()
    updated["id"] = student_id
    data[index] = updated
    save_data(data)
    return {"message": "Student updated successfully", "student": updated}


@app.delete("/students/{student_id}")
def delete_student(student_id: int, _=Depends(get_current_user)):
    data = load_data()
    index = find_index(data, student_id)
    if index is None:
        raise HTTPException(status_code=404, detail="Student not found")
    data.pop(index)
    save_data(data)
    return {"message": "Student deleted successfully"}


@app.delete("/students")
def delete_all_students(_=Depends(require_admin)):
    data = load_data()
    count = len(data)
    save_data([])
    return {"message": f"Deleted {count} students"}
