# API Contract: Eye Clinic Website — Iteration 1

**Base URL**: `http://localhost:8000`
**Auth**: `Authorization: Bearer <JWT>` on all protected endpoints
**Content-Type**: `application/json`

---

## Authentication

### POST /auth/register
Self-registration for patients only. No auth required.

**Request**
```json
{
  "full_name": "Jane Doe",
  "email": "jane@example.com",
  "password": "secret123",
  "date_of_birth": "1990-05-15",
  "contact_number": "9876543210"
}
```

**Response 201**
```json
{
  "id": 1,
  "email": "jane@example.com",
  "role": "patient",
  "full_name": "Jane Doe"
}
```

**Errors**: 400 email already registered · 422 validation failure

---

### POST /auth/login
All roles. Returns JWT token.

**Request**
```json
{ "email": "jane@example.com", "password": "secret123" }
```

**Response 200**
```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "role": "patient",
  "user_id": 1
}
```

**Errors**: 401 invalid credentials · 403 inactive account

---

### GET /auth/me
Returns the currently authenticated user's profile. Protected.

**Response 200**
```json
{
  "id": 1,
  "email": "jane@example.com",
  "role": "patient",
  "full_name": "Jane Doe"
}
```

---

## Patients

All `/patients` endpoints require authentication. Write operations (POST/PUT) are restricted to `staff`.

### GET /patients
*Roles*: staff

Query params: `name` (partial match), `skip` (default 0), `limit` (default 20)

**Response 200**
```json
[
  {
    "id": 1,
    "full_name": "Jane Doe",
    "email": "jane@example.com",
    "date_of_birth": "1990-05-15",
    "contact_number": "9876543210",
    "medical_notes": null
  }
]
```

---

### GET /patients/{id}
*Roles*: staff, doctor (read-only for their own appointment patients)

**Response 200** — same as single item from GET /patients list
**Errors**: 404 not found · 403 doctor accessing unrelated patient

---

### PUT /patients/{id}
*Roles*: staff only

**Request** — same fields as registration (all optional, partial update)
```json
{ "medical_notes": "Prescribed glasses June 2026." }
```

**Response 200** — updated patient object
**Errors**: 404 · 403 · 422

---

## Doctors

### GET /doctors
*Roles*: all authenticated

**Response 200**
```json
[
  { "id": 1, "full_name": "Dr. Rajan", "specialization": "Ophthalmologist" }
]
```

---

### GET /doctors/{id}/slots
*Roles*: all authenticated

Query params: `date` (required, format `YYYY-MM-DD`)

**Response 200**
```json
[
  { "id": 10, "start_time": "09:00", "is_available": true },
  { "id": 11, "start_time": "09:30", "is_available": false }
]
```

---

## Time Slots (Staff Management)

### POST /doctors/{id}/slots
*Roles*: staff only. Creates one or more 30-minute slots for a doctor on a given date.

**Request**
```json
{
  "slot_date": "2026-12-20",
  "start_times": ["09:00", "09:30", "10:00", "10:30"]
}
```

**Response 201**
```json
{ "created": 4, "skipped_duplicates": 0 }
```

**Errors**: 400 past date · 422 invalid time format · 403

---

### DELETE /doctors/{id}/slots/{slot_id}
*Roles*: staff only. Only available (unbooked) slots can be deleted.

**Response 204**
**Errors**: 404 · 403 · 409 slot already booked (cannot delete)

---

## Appointments

### GET /appointments
*Roles*: staff (all), doctor (own), patient (own)

Query params (staff only): `doctor_id`, `patient_id`, `status`, `date`

**Response 200**
```json
[
  {
    "id": 5,
    "patient": { "id": 1, "full_name": "Jane Doe" },
    "doctor": { "id": 1, "full_name": "Dr. Rajan" },
    "slot_date": "2026-12-20",
    "start_time": "09:00",
    "status": "scheduled",
    "booked_at": "2026-12-12T10:30:00Z"
  }
]
```

---

### POST /appointments
*Roles*: staff, patient

**Request**
```json
{
  "patient_id": 1,
  "timeslot_id": 10
}
```

> Patients can only book for themselves (`patient_id` is ignored; taken from JWT). Staff may specify any `patient_id`.

**Response 201**
```json
{ "id": 5, "status": "scheduled", "slot_date": "2026-12-20", "start_time": "09:00" }
```

**Errors**: 409 slot already booked · 404 slot not found · 403

---

### PUT /appointments/{id}/cancel
*Roles*: staff (always), doctor (own), patient (own, >2 hrs before slot)

**Request**: no body

**Response 200**
```json
{ "id": 5, "status": "cancelled", "cancelled_at": "2026-12-12T11:00:00Z" }
```

**Errors**: 403 patient inside 2-hr window (422 with message) · 404 · 409 already cancelled/completed

---

### PUT /appointments/{id}/complete
*Roles*: doctor only (own appointments)

**Request**: no body

**Response 200**
```json
{ "id": 5, "status": "completed", "completed_at": "2026-12-20T09:35:00Z" }
```

**Errors**: 403 not the assigned doctor · 409 not in scheduled state · 404

---

## Error Response Shape

All errors return:
```json
{ "detail": "Human-readable message describing the error." }
```

HTTP status codes used: 200, 201, 204, 400, 401, 403, 404, 409, 422
