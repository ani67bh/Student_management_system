# Implementation Plan: Eye Clinic Website — Iteration 1

**Branch**: `001-eye-clinic-website` | **Date**: 2026-12-12 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-eye-clinic-website/spec.md`

## Summary

Build a web-based eye clinic management system with three user roles (Doctor, Staff, Patient). Staff manage patient records and all appointments; doctors manage their own schedule and mark consultations complete; patients self-register and self-book/cancel via a React dashboard. Backend is a FastAPI REST API with JWT authentication and SQLite persistence; frontend is a React SPA with role-based routing.

## Technical Context

**Language/Version**: Python 3.11+ (backend) · Node.js 20+ / TypeScript (frontend)

**Primary Dependencies**:
- Backend: FastAPI, Pydantic v2, SQLAlchemy 2.x, python-jose (JWT), passlib (bcrypt), uvicorn
- Frontend: React 18, React Router v6, Axios, TailwindCSS (or plain CSS)

**Storage**: SQLite (single file `clinic.db` at repo root of `one_eye_clinic/`)

**Testing**: pytest + httpx (backend async tests) · Jest + React Testing Library (frontend)

**Target Platform**: Web browser, desktop-first layout

**Project Type**: Web application — React SPA frontend + FastAPI REST backend

**Performance Goals**: Login <5 s · Patient search <10 s · Full booking flow <2 min · Cancellation <30 s

**Constraints**: Desktop-first; single clinic; no email/SMS notifications; no payments; SQLite (no Postgres migration needed in iteration 1); patient self-cancel blocked within 2 hours of appointment

**Scale/Scope**: Single clinic; small concurrent user base (<50 simultaneous users expected)

## Constitution Check

Constitution is a placeholder template — no ratified principles or governance gates apply. No violations to flag.

*Re-check after Phase 1 design*: N/A — constitution not ratified.

## Project Structure

### Documentation (this feature)

```text
specs/001-eye-clinic-website/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── api.md           ← Phase 1 output
└── tasks.md             ← Phase 2 output (/speckit-tasks — NOT created here)
```

### Source Code (repository root)

```text
one_eye_clinic/
├── backend/
│   ├── main.py                   # FastAPI app + router registration
│   ├── database.py               # SQLAlchemy engine, session factory
│   ├── dependencies.py           # get_db(), get_current_user(), role guards
│   ├── models/
│   │   ├── user.py               # User ORM model
│   │   ├── patient.py            # Patient ORM model
│   │   ├── doctor.py             # Doctor ORM model
│   │   ├── staff.py              # Staff ORM model
│   │   ├── timeslot.py           # TimeSlot ORM model
│   │   └── appointment.py        # Appointment ORM model
│   ├── schemas/
│   │   ├── auth.py               # Login/Register request+response schemas
│   │   ├── patient.py            # Patient CRUD schemas
│   │   ├── doctor.py             # Doctor + slot schemas
│   │   └── appointment.py        # Appointment schemas
│   ├── routers/
│   │   ├── auth.py               # POST /auth/register, /auth/login, /auth/me
│   │   ├── patients.py           # CRUD /patients
│   │   ├── doctors.py            # GET /doctors, /doctors/{id}/slots
│   │   ├── slots.py              # POST/DELETE /doctors/{id}/slots (staff)
│   │   └── appointments.py       # CRUD /appointments + status transitions
│   ├── services/
│   │   ├── auth_service.py       # Password hashing, JWT issue/verify
│   │   ├── slot_service.py       # Slot generation, availability logic
│   │   └── appointment_service.py # Booking, cancellation cut-off, completion
│   └── tests/
│       ├── test_auth.py
│       ├── test_patients.py
│       ├── test_slots.py
│       └── test_appointments.py
├── frontend/
│   ├── src/
│   │   ├── App.tsx               # Router root with role-based redirect
│   │   ├── context/
│   │   │   └── AuthContext.tsx   # JWT storage, current user, login/logout
│   │   ├── services/
│   │   │   └── api.ts            # Axios instance with auth header injection
│   │   ├── pages/
│   │   │   ├── Login.tsx
│   │   │   ├── Register.tsx      # Patient self-registration
│   │   │   ├── PatientDashboard.tsx
│   │   │   ├── DoctorDashboard.tsx
│   │   │   └── StaffDashboard.tsx
│   │   └── components/
│   │       ├── AppointmentCard.tsx
│   │       ├── SlotPicker.tsx
│   │       ├── PatientForm.tsx
│   │       └── ProtectedRoute.tsx
│   └── tests/
│       └── ...
└── clinic.db                     # SQLite database (gitignored)
```

**Structure Decision**: Web application layout (Option 2). Backend and frontend are co-located under `one_eye_clinic/` with separate `backend/` and `frontend/` directories. No monorepo tooling required at this scale.

## Complexity Tracking

No constitution violations — section not applicable.
