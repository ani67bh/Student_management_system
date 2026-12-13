# Data Model: Eye Clinic Website — Iteration 1

**Date**: 2026-12-12 | **Storage**: SQLite via SQLAlchemy 2.x

---

## Entity Overview

```
users ──< patients
users ──< doctors ──< time_slots ──< appointments >── patients
users ──< staff
```

---

## Entities

### users

Central identity table. All login accounts belong here regardless of role.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | INTEGER | PK, autoincrement | |
| email | TEXT | UNIQUE, NOT NULL | Used as login username |
| password_hash | TEXT | NOT NULL | bcrypt via passlib |
| role | TEXT | NOT NULL, CHECK IN ('doctor','staff','patient') | Drives access control |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE | Soft-disable accounts |
| created_at | DATETIME | NOT NULL, DEFAULT now | |

**Uniqueness**: `email` is globally unique across all roles.

---

### patients

Extended profile for users with role = 'patient'. Created automatically on self-registration.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | INTEGER | PK, autoincrement | |
| user_id | INTEGER | FK → users.id, UNIQUE, NOT NULL | 1-to-1 with users |
| full_name | TEXT | NOT NULL, min length 1 | |
| date_of_birth | DATE | NOT NULL | |
| contact_number | TEXT | NOT NULL, 7–15 chars | |
| medical_notes | TEXT | NULLABLE | Staff-editable free text |

---

### doctors

Extended profile for users with role = 'doctor'. Created by staff (no self-registration for doctors in iteration 1).

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | INTEGER | PK, autoincrement | |
| user_id | INTEGER | FK → users.id, UNIQUE, NOT NULL | 1-to-1 with users |
| full_name | TEXT | NOT NULL | |
| specialization | TEXT | NOT NULL | e.g., "Ophthalmologist" |

---

### staff

Extended profile for users with role = 'staff'. Created by admin/seeding (no self-registration for staff in iteration 1).

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | INTEGER | PK, autoincrement | |
| user_id | INTEGER | FK → users.id, UNIQUE, NOT NULL | 1-to-1 with users |
| full_name | TEXT | NOT NULL | |

---

### time_slots

One row per 30-minute bookable block per doctor per day. Created and deleted by staff.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | INTEGER | PK, autoincrement | |
| doctor_id | INTEGER | FK → doctors.id, NOT NULL | |
| slot_date | DATE | NOT NULL | |
| start_time | TEXT | NOT NULL | ISO format "HH:MM" (e.g., "09:00") |
| is_available | BOOLEAN | NOT NULL, DEFAULT TRUE | FALSE when booked |

**Uniqueness**: `UNIQUE(doctor_id, slot_date, start_time)` — prevents duplicate slot creation.

**Invariant**: `is_available` is set to FALSE atomically within the same transaction that creates an Appointment row referencing this slot.

---

### appointments

Links one patient to one doctor's time slot. Central transaction record of the system.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | INTEGER | PK, autoincrement | |
| patient_id | INTEGER | FK → patients.id, NOT NULL | |
| doctor_id | INTEGER | FK → doctors.id, NOT NULL | Denormalized for query convenience |
| timeslot_id | INTEGER | FK → time_slots.id, UNIQUE, NOT NULL | UNIQUE enforces 1 appointment per slot |
| status | TEXT | NOT NULL, DEFAULT 'scheduled', CHECK IN ('scheduled','cancelled','completed') | |
| booked_at | DATETIME | NOT NULL, DEFAULT now | |
| cancelled_at | DATETIME | NULLABLE | Set when status → 'cancelled' |
| completed_at | DATETIME | NULLABLE | Set when status → 'completed' |

**Uniqueness**: `timeslot_id` is UNIQUE — a slot can only be linked to one appointment.

---

## State Transitions

### Appointment Status

```
                  [booked]
                     │
              status = scheduled
                 /           \
      (staff/doctor/        (doctor action
    patient cancel*)         after visit)
               │                   │
        status = cancelled   status = completed
               │
      time_slot.is_available → TRUE
```

*Patient self-cancel only allowed if `time_slot.slot_date + start_time > now() + 2 hours`.

### Allowed Transitions

| From | To | Who |
|------|----|-----|
| scheduled | cancelled | Staff (always), Doctor (own), Patient (>2 hrs before) |
| scheduled | completed | Doctor (own appointments only) |
| cancelled | — | No further transitions |
| completed | — | No further transitions |

---

## Validation Rules

| Entity | Field | Rule |
|--------|-------|------|
| users | email | Valid email format; globally unique |
| users | password | Min 8 characters (enforced at registration) |
| patients | contact_number | 7–15 characters |
| patients | date_of_birth | Must be in the past |
| time_slots | start_time | Must be a valid "HH:MM" on a 30-min boundary (e.g., "09:00", "09:30") |
| time_slots | slot_date | Must be today or in the future (staff cannot create slots in the past) |
| appointments | booking | `time_slot.is_available` must be TRUE at time of booking |
| appointments | patient cancel | `slot_date + start_time > now() + 2 hours` |

---

## Relationships Summary

| Relationship | Cardinality | Notes |
|---|---|---|
| users → patients | 1-to-1 | patient role only |
| users → doctors | 1-to-1 | doctor role only |
| users → staff | 1-to-1 | staff role only |
| doctors → time_slots | 1-to-many | a doctor has many slots |
| patients → appointments | 1-to-many | a patient can have many appointments |
| doctors → appointments | 1-to-many | a doctor can have many appointments |
| time_slots → appointments | 1-to-1 (UNIQUE FK) | each slot maps to at most one appointment |
