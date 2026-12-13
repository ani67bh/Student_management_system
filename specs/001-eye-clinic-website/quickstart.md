# Quickstart Validation Guide: Eye Clinic Website — Iteration 1

**Purpose**: Prove the feature works end-to-end after implementation.
**Refer to**: [data-model.md](./data-model.md) · [contracts/api.md](./contracts/api.md)

---

## Prerequisites

| Requirement | Check |
|---|---|
| Python 3.11+ | `python --version` |
| Node.js 20+ | `node --version` |
| `.venv` with backend deps installed | `pip install fastapi pydantic sqlalchemy python-jose passlib uvicorn httpx pytest` |
| Frontend deps installed | `cd one_eye_clinic/frontend && npm install` |

---

## Setup

```bash
# 1. Start backend
cd one_eye_clinic/backend
uvicorn main:app --reload --port 8000

# 2. Start frontend (separate terminal)
cd one_eye_clinic/frontend
npm start   # opens http://localhost:3000

# 3. Seed initial data (staff + doctor accounts — patients self-register)
# Either via API calls below or a seed script
```

---

## Validation Scenarios

Work through these in order. Each builds on the previous state.

---

### S1 — Staff Login

**Goal**: Confirm staff can log in and reach their dashboard.

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"staff@clinic.com","password":"staffpass"}'
```

**Expected**: HTTP 200, `role: "staff"`, `access_token` present.

In the browser: navigate to `http://localhost:3000`, log in as staff → Staff Dashboard loads.

---

### S2 — Doctor Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"doctor@clinic.com","password":"doctorpass"}'
```

**Expected**: HTTP 200, `role: "doctor"` → Doctor Dashboard loads in browser.

---

### S3 — Patient Self-Registration

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Alice Smith",
    "email": "alice@example.com",
    "password": "alicepass",
    "date_of_birth": "1992-03-10",
    "contact_number": "9876543210"
  }'
```

**Expected**: HTTP 201, patient account created immediately. Log in as Alice → Patient Dashboard loads.

---

### S4 — Staff Creates Time Slots for Doctor

Using staff JWT from S1:

```bash
curl -X POST http://localhost:8000/doctors/1/slots \
  -H "Authorization: Bearer <STAFF_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"slot_date":"2026-12-20","start_times":["09:00","09:30","10:00"]}'
```

**Expected**: HTTP 201, `created: 3`.

---

### S5 — Patient Books an Appointment

Using patient JWT from S3:

```bash
curl -X POST http://localhost:8000/appointments \
  -H "Authorization: Bearer <PATIENT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"patient_id": 1, "timeslot_id": 10}'
```

**Expected**: HTTP 201, `status: "scheduled"`.

In browser: Alice's dashboard shows the appointment.

---

### S6 — Double-Booking Prevention

Attempt to book the same `timeslot_id` again (as staff or second patient):

**Expected**: HTTP 409, detail message indicating slot is already booked.

---

### S7 — Patient Cancels Appointment (outside 2-hr window)

```bash
curl -X PUT http://localhost:8000/appointments/5/cancel \
  -H "Authorization: Bearer <PATIENT_TOKEN>"
```

**Expected**: HTTP 200, `status: "cancelled"`. Slot is freed (verify via GET /doctors/1/slots).

---

### S8 — Patient Cannot Cancel Within 2-Hour Window

Book an appointment for a slot within 2 hours from now, then attempt to cancel as patient:

**Expected**: HTTP 422, detail message explains the 2-hour cut-off. Staff cancellation of same appointment succeeds (HTTP 200).

---

### S9 — Doctor Marks Appointment as Completed

```bash
curl -X PUT http://localhost:8000/appointments/5/complete \
  -H "Authorization: Bearer <DOCTOR_TOKEN>"
```

**Expected**: HTTP 200, `status: "completed"`. Subsequent cancel attempt returns 409.

---

### S10 — Role Isolation Check

- Patient token → `GET /patients` → **Expected**: HTTP 403
- Patient token → `GET /appointments` → **Expected**: HTTP 200, only own appointments returned
- Doctor token → `PUT /patients/1` → **Expected**: HTTP 403

---

## Automated Tests

```bash
cd one_eye_clinic/backend
pytest tests/ -v
```

**Expected**: All tests pass. Key coverage areas:
- `test_auth.py` — register, login, invalid credentials, duplicate email
- `test_patients.py` — CRUD, search, role guards
- `test_slots.py` — create, delete, duplicate prevention, past-date rejection
- `test_appointments.py` — booking, double-booking, cancellation cut-off, completion lifecycle

---

## Success Criteria Checklist

| Criterion | How to verify |
|---|---|
| SC-001: Login <5 s | Observe browser login response time |
| SC-002: Patient search <10 s | Staff dashboard name search |
| SC-003: Booking flow <2 min | Time the full booking flow in browser |
| SC-004: Cancellation <30 s | Time cancel action in browser |
| SC-005: Double-booking 0% | S6 above |
| SC-006: Status updates immediate | Verify no manual refresh needed after S7/S9 |
