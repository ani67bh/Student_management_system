# Tasks: Eye Clinic Website — Iteration 1

**Input**: Design documents from `specs/001-eye-clinic-website/`

**Prerequisites**: plan.md ✓ · spec.md ✓ · research.md ✓ · data-model.md ✓ · contracts/api.md ✓ · quickstart.md ✓

**Tests**: Not requested — no test tasks generated. Automated test coverage can be added via `/speckit-converge` after implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no cross-dependencies)
- **[Story]**: Which user story this task belongs to (US1–US5, maps to spec.md)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the project skeleton and install all dependencies before any feature work begins.

- [x] T001 Create project directories: `one_eye_clinic/backend/`, `one_eye_clinic/frontend/`, and all subdirectories per `plan.md` source tree (`models/`, `schemas/`, `routers/`, `services/`, `tests/`)
- [x] T002 Initialize backend Python environment: add `fastapi`, `pydantic`, `sqlalchemy`, `python-jose[cryptography]`, `passlib[bcrypt]`, `uvicorn`, `httpx`, `pytest` to `one_eye_clinic/backend/requirements.txt` and install into `.venv`
- [x] T003 [P] Initialize frontend React/TypeScript app in `one_eye_clinic/frontend/` using Create React App or Vite with TypeScript template; install `react-router-dom`, `axios`, and `tailwindcss`
- [x] T004 [P] Create `.gitignore` at repo root covering `clinic.db`, `__pycache__/`, `*.pyc`, `node_modules/`, `.env`, `one_eye_clinic/frontend/build/`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core shared infrastructure that ALL user stories depend on. No story work starts until this phase is complete.

**⚠️ CRITICAL**: Complete this phase before starting any Phase 3+ tasks.

- [x] T005 Create `one_eye_clinic/backend/database.py`: SQLAlchemy engine pointing to `clinic.db`, `SessionLocal` factory, `Base` declarative base, and `get_db()` dependency yielding a session
- [x] T006 Create `one_eye_clinic/backend/models/user.py`: `User` ORM model with columns `id`, `email` (UNIQUE NOT NULL), `password_hash`, `role` (CHECK IN `'doctor'`/`'staff'`/`'patient'`), `is_active` (DEFAULT TRUE), `created_at` — see `data-model.md` → `users`
- [x] T007 [P] Create `one_eye_clinic/backend/models/patient.py`: `Patient` ORM model with FK to `users.id` (UNIQUE), `full_name`, `date_of_birth`, `contact_number` (7–15 chars enforced at schema layer), `medical_notes` (nullable) — see `data-model.md` → `patients`
- [x] T008 [P] Create `one_eye_clinic/backend/models/doctor.py`: `Doctor` ORM model with FK to `users.id` (UNIQUE), `full_name`, `specialization` — see `data-model.md` → `doctors`
- [x] T009 [P] Create `one_eye_clinic/backend/models/staff.py`: `Staff` ORM model with FK to `users.id` (UNIQUE), `full_name` — see `data-model.md` → `staff`
- [x] T010 [P] Create `one_eye_clinic/backend/models/timeslot.py`: `TimeSlot` ORM model with FK to `doctors.id`, `slot_date` (DATE), `start_time` (TEXT "HH:MM"), `is_available` (DEFAULT TRUE); add UNIQUE constraint on `(doctor_id, slot_date, start_time)` — see `data-model.md` → `time_slots`
- [x] T011 Create `one_eye_clinic/backend/models/appointment.py`: `Appointment` ORM model with FKs to `patients.id`, `doctors.id`, `time_slots.id` (UNIQUE FK — one appointment per slot); `status` (CHECK IN `'scheduled'`/`'cancelled'`/`'completed'`, DEFAULT `'scheduled'`); `booked_at`, `cancelled_at` (nullable), `completed_at` (nullable) — see `data-model.md` → `appointments`; depends on T007, T008, T010
- [x] T012 Create `one_eye_clinic/backend/services/auth_service.py`: `hash_password()`, `verify_password()` using passlib/bcrypt; `create_access_token()`, `decode_access_token()` using python-jose with HS256; token expiry configurable via env var (default 8 hours)
- [x] T013 Create `one_eye_clinic/backend/dependencies.py`: `get_db()` re-export, `get_current_user()` (decodes JWT from `Authorization: Bearer` header, returns User), `require_role(*roles)` guard raising HTTP 403 if user role not in allowed set
- [x] T014 Create `one_eye_clinic/backend/main.py`: FastAPI app instance, CORS middleware (allow `http://localhost:3000`), include routers (stubs acceptable now — will be populated per story), create all tables on startup via `Base.metadata.create_all()`
- [x] T015 [P] Create `one_eye_clinic/frontend/src/context/AuthContext.tsx`: React context storing `accessToken`, `role`, `userId`; `login()` stores token to `localStorage`; `logout()` clears it; `useAuth()` hook for consumers
- [x] T016 [P] Create `one_eye_clinic/frontend/src/services/api.ts`: Axios instance with `baseURL = http://localhost:3000`... wait, `http://localhost:8000`; request interceptor attaches `Authorization: Bearer <token>` from AuthContext; response interceptor redirects to `/login` on 401
- [x] T017 [P] Create `one_eye_clinic/frontend/src/components/ProtectedRoute.tsx`: wrapper component that checks `AuthContext` for a valid token and required role; redirects to `/login` if not authenticated or role mismatch
- [x] T018 Create `one_eye_clinic/backend/seed.py`: script that creates one staff account (`staff@clinic.com` / `staffpass123`) and one doctor account (`doctor@clinic.com` / `doctorpass123`) if they do not already exist; run once to bootstrap the system

**Checkpoint**: Database, all ORM models, JWT service, and role guards are ready. User story implementation can begin.

---

## Phase 3: User Story 1 — Doctor & Staff Secure Login (Priority: P1) 🎯 MVP

**Goal**: Doctors and staff can log in with credentials and reach their role-appropriate dashboard. Logout terminates the session.

**Independent Test**: Create staff + doctor accounts via `seed.py`, log in as each via `POST /auth/login`, confirm `role` in JWT, confirm correct dashboard loads in browser. Verify invalid credentials return 401.

- [x] T019 [US1] Create `one_eye_clinic/backend/schemas/auth.py`: Pydantic models `LoginRequest` (email, password), `LoginResponse` (access_token, token_type, role, user_id), `UserResponse` (id, email, role, full_name); enforce `email` as valid email format and `password` min 8 chars on input — see `data-model.md` → `users.email`, `users.password`
- [x] T020 [US1] Implement `POST /auth/login` and `GET /auth/me` in `one_eye_clinic/backend/routers/auth.py`; login verifies password with `auth_service`, issues JWT; `/me` returns current user profile; register router in `main.py` under prefix `/auth`
- [x] T021 [P] [US1] Create `one_eye_clinic/frontend/src/pages/Login.tsx`: email + password form; calls `POST /auth/login`; on success calls `AuthContext.login()` and redirects by role (staff → `/staff`, doctor → `/doctor`)
- [x] T022 [P] [US1] Create `one_eye_clinic/frontend/src/pages/DoctorDashboard.tsx`: skeleton page behind `ProtectedRoute role="doctor"`; shows doctor name in header, placeholder sections for "My Appointments" and "My Patients"; logout button calls `AuthContext.logout()`
- [x] T023 [P] [US1] Create `one_eye_clinic/frontend/src/pages/StaffDashboard.tsx`: skeleton page behind `ProtectedRoute role="staff"`; shows staff name in header, placeholder tab sections for Appointments / Patients / Slots; logout button
- [x] T024 [US1] Wire role-based routing in `one_eye_clinic/frontend/src/App.tsx`: `/login` → `Login.tsx`; `/doctor` → `DoctorDashboard.tsx` (doctor only); `/staff` → `StaffDashboard.tsx` (staff only); unknown routes redirect to `/login`

**Checkpoint**: US1 fully functional. Doctors and staff can log in and reach their dashboards. Invalid login is rejected. Logout works.

---

## Phase 4: User Story 5 — Patient Self-Service Booking & Cancellation (Priority: P2)

**Goal**: Patients can self-register, log in, view their appointments, book a new appointment, and cancel one (outside the 2-hour window).

**Independent Test**: Register as a new patient via `POST /auth/register`, log in, fetch available slots for a doctor (`GET /doctors/1/slots?date=...`), book an appointment, confirm it appears in `GET /appointments`, cancel it and confirm status changes to "cancelled" and slot is freed. Verify cancel fails within 2-hour window.

- [x] T025 [US5] Extend `one_eye_clinic/backend/schemas/auth.py` with `PatientRegisterRequest` (full_name, email, password min 8 chars, date_of_birth, contact_number 7–15 chars) and `PatientRegisterResponse` — see `data-model.md` → `patients.contact_number`, `patients.date_of_birth`
- [x] T026 [US5] Implement `POST /auth/register` in `one_eye_clinic/backend/routers/auth.py`: creates `User` (role=patient) + `Patient` profile in a single transaction; returns 400 if email already registered; account is immediately active — see `data-model.md` → `users.email` uniqueness
- [x] T027 [P] [US5] Create `one_eye_clinic/backend/schemas/doctor.py`: `DoctorResponse` (id, full_name, specialization), `SlotResponse` (id, start_time, is_available)
- [x] T028 [P] [US5] Create `one_eye_clinic/backend/schemas/appointment.py`: `AppointmentCreate` (patient_id, timeslot_id), `AppointmentResponse` (id, patient summary, doctor summary, slot_date, start_time, status, booked_at)
- [x] T029 [US5] Implement `GET /doctors` and `GET /doctors/{id}/slots?date=` in `one_eye_clinic/backend/routers/doctors.py`; slots endpoint returns all slots for that doctor+date with `is_available` flag; register router in `main.py`
- [x] T030 [US5] Create `one_eye_clinic/backend/services/slot_service.py`: `get_available_slots(doctor_id, date, db)` returns TimeSlot rows where `is_available=True`; `mark_slot_booked(slot_id, db)` sets `is_available=False`; `release_slot(slot_id, db)` sets `is_available=True`
- [x] T031 [US5] Create `one_eye_clinic/backend/services/appointment_service.py`: `book_appointment(patient_id, timeslot_id, db)` — wraps availability check + Appointment insert + slot mark-booked in one transaction; raises 409 if slot not available. `cancel_appointment(appointment_id, actor, db)` — enforces 2-hour cut-off for patient role (raises 422 if within window), releases slot, sets `cancelled_at` — see `data-model.md` → `appointments` state transitions and `time_slots.is_available` invariant
- [x] T032 [US5] Implement `POST /appointments` in `one_eye_clinic/backend/routers/appointments.py`: patients can only book for themselves (patient_id from JWT); delegates to `appointment_service.book_appointment()`; register router in `main.py`
- [x] T033 [US5] Implement `GET /appointments` (patient-scoped) in `one_eye_clinic/backend/routers/appointments.py`: patients see only their own appointments
- [x] T034 [US5] Implement `PUT /appointments/{id}/cancel` (patient path) in `one_eye_clinic/backend/routers/appointments.py`: delegates to `appointment_service.cancel_appointment()`; returns 422 with message when within 2-hour window — see `data-model.md` → `appointments` patient cancel rule
- [x] T035 [P] [US5] Create `one_eye_clinic/frontend/src/pages/Register.tsx`: public registration form collecting full_name, email, password, date_of_birth, contact_number; calls `POST /auth/register`; on success redirects to `/login` with success message
- [x] T036 [P] [US5] Create `one_eye_clinic/frontend/src/components/SlotPicker.tsx`: accepts `doctorId` and `date` props; fetches `GET /doctors/{id}/slots`; renders available 30-minute slots as selectable buttons; disabled slots shown greyed out
- [x] T037 [P] [US5] Create `one_eye_clinic/frontend/src/components/AppointmentCard.tsx`: displays appointment summary (doctor name, date, time, status badge); shows Cancel button only when status is "scheduled" AND slot is more than 2 hours away; calls `PUT /appointments/{id}/cancel` on click
- [x] T038 [US5] Create `one_eye_clinic/frontend/src/pages/PatientDashboard.tsx`: behind `ProtectedRoute role="patient"`; lists patient's appointments using `AppointmentCard`; includes a "Book New Appointment" section with doctor selector, date picker, and `SlotPicker`; auto-refreshes appointment list after booking or cancellation
- [x] T039 [US5] Wire patient routes in `one_eye_clinic/frontend/src/App.tsx`: add `/register` → `Register.tsx` (public); add `/patient` → `PatientDashboard.tsx` (patient role); update `Login.tsx` redirect to send patients to `/patient`

**Checkpoint**: US5 fully functional. Patients can self-register, log in, book, and cancel appointments independently of staff.

---

## Phase 5: User Story 2 — Patient Information Management (Priority: P2)

**Goal**: Staff can create, view, search, and update patient records. Doctors can view (read-only) patient records for their appointments.

**Independent Test**: Log in as staff, create a new patient via `POST /patients` (or validate that registration created it), search by name via `GET /patients?name=`, update medical notes via `PUT /patients/{id}`. Log in as doctor and confirm read-only access. Confirm doctor gets 403 on `PUT`.

- [x] T040 [US2] Create `one_eye_clinic/backend/schemas/patient.py`: `PatientCreate` (full_name, email, password, date_of_birth, contact_number), `PatientUpdate` (all fields optional), `PatientDetail` (all fields including medical_notes); enforce `contact_number` 7–15 chars and `date_of_birth` must be in the past — see `data-model.md` → `patients.contact_number`, `patients.date_of_birth`
- [x] T041 [US2] Implement `GET /patients` in `one_eye_clinic/backend/routers/patients.py`: staff only; supports `name` partial-match query param, `skip`, `limit`; register router in `main.py`
- [x] T042 [P] [US2] Implement `GET /patients/{id}` in `one_eye_clinic/backend/routers/patients.py`: accessible by staff (always) and doctor (only if that patient has an appointment with them); returns 403 otherwise
- [x] T043 [US2] Implement `PUT /patients/{id}` in `one_eye_clinic/backend/routers/patients.py`: staff only; partial update — only provided fields are changed; returns updated `PatientDetail`
- [x] T044 [P] [US2] Create `one_eye_clinic/frontend/src/components/PatientForm.tsx`: reusable form for displaying/editing patient fields (full_name, date_of_birth, contact_number, medical_notes); accepts `readOnly` prop for doctor view; submits `PUT /patients/{id}` on save
- [x] T045 [US2] Add patient list tab to `one_eye_clinic/frontend/src/pages/StaffDashboard.tsx`: search box triggers `GET /patients?name=`; results rendered as a list; clicking a row opens `PatientForm` in edit mode
- [x] T046 [US2] Add read-only patient detail panel to `one_eye_clinic/frontend/src/pages/DoctorDashboard.tsx`: doctor can click a patient from their appointment list to view `PatientForm` in `readOnly` mode

**Checkpoint**: US2 fully functional. Staff can manage patient records; doctors can view them.

---

## Phase 6: User Story 3 — Staff Appointment Booking (Priority: P3)

**Goal**: Staff can create time slots for a doctor on a given date, then book appointments for any patient.

**Independent Test**: Log in as staff, create slots for a doctor via `POST /doctors/{id}/slots`, confirm they appear in `GET /doctors/{id}/slots`, book an appointment for a patient via `POST /appointments`, confirm it appears on the doctor's dashboard.

- [x] T047 [US3] Extend `one_eye_clinic/backend/services/slot_service.py` with `create_slots(doctor_id, slot_date, start_times, db)`: validates `slot_date` is not in the past; validates each `start_time` is on a 30-min boundary ("HH:MM" format, minutes must be 00 or 30); inserts slots skipping duplicates — see `data-model.md` → `time_slots.slot_date`, `time_slots.start_time`
- [x] T048 [US3] Create `one_eye_clinic/backend/schemas/doctor.py` additions: `SlotCreateRequest` (slot_date, start_times list), `SlotCreateResponse` (created count, skipped_duplicates count)
- [x] T049 [US3] Implement `POST /doctors/{id}/slots` (staff only) and `DELETE /doctors/{id}/slots/{slot_id}` (staff only, unbooked slots only) in `one_eye_clinic/backend/routers/slots.py`; register router in `main.py`; `DELETE` returns 409 if slot is already booked
- [x] T050 [US3] Extend `POST /appointments` in `one_eye_clinic/backend/routers/appointments.py` to allow staff to specify any `patient_id`; patients are still restricted to booking only for themselves
- [x] T051 [US3] Add slot management panel to `one_eye_clinic/frontend/src/pages/StaffDashboard.tsx`: doctor selector + date picker + multi-select of time slots (09:00–17:00 in 30-min increments); submit calls `POST /doctors/{id}/slots`
- [x] T052 [US3] Add staff appointment booking flow to `one_eye_clinic/frontend/src/pages/StaffDashboard.tsx`: patient search → doctor selector → date picker → `SlotPicker` → confirm; calls `POST /appointments`; refreshes appointment list on success

**Checkpoint**: US3 fully functional. Staff can create slots and book appointments for any patient.

---

## Phase 7: User Story 4 — Appointment Cancellation & Completion (Priority: P4)

**Goal**: Staff and doctors can cancel any scheduled appointment. Doctors can mark their own appointments as Completed. Staff can delete unbooked slots.

**Independent Test**: Log in as doctor, cancel a scheduled appointment → status = "cancelled", slot freed. Mark another appointment as completed → status = "completed", cancel attempt on completed returns 409. Log in as staff, cancel an appointment inside the 2-hour window (should succeed for staff). Verify `GET /appointments` for staff returns all appointments with filtering.

- [x] T053 [US4] Extend `one_eye_clinic/backend/services/appointment_service.py` with `complete_appointment(appointment_id, doctor_user_id, db)`: verifies the calling doctor owns the appointment; verifies status is "scheduled"; transitions to "completed", sets `completed_at` — see `data-model.md` → `appointments` state transitions (scheduled → completed, doctor only)
- [x] T054 [US4] Extend `PUT /appointments/{id}/cancel` in `one_eye_clinic/backend/routers/appointments.py` to cover staff (no cut-off) and doctor (own appointments, no cut-off) roles in addition to the patient path from T034
- [x] T055 [US4] Implement `PUT /appointments/{id}/complete` (doctor only, own appointments) in `one_eye_clinic/backend/routers/appointments.py`; delegates to `appointment_service.complete_appointment()`; returns 403 if not the assigned doctor, 409 if not in scheduled state
- [x] T056 [US4] Implement `GET /appointments` for staff (all appointments, supports `doctor_id`, `patient_id`, `status`, `date` filters) and doctor (own appointments only) in `one_eye_clinic/backend/routers/appointments.py`
- [x] T057 [P] [US4] Add appointment list with Cancel button to `one_eye_clinic/frontend/src/pages/StaffDashboard.tsx`: fetches `GET /appointments` (all); shows patient, doctor, date, time, status; Cancel button calls `PUT /appointments/{id}/cancel`; list auto-refreshes after action
- [x] T058 [P] [US4] Add appointment list with Cancel and "Mark Complete" buttons to `one_eye_clinic/frontend/src/pages/DoctorDashboard.tsx`: fetches doctor-scoped `GET /appointments`; Cancel calls `PUT /appointments/{id}/cancel`; "Mark Complete" calls `PUT /appointments/{id}/complete`; both auto-refresh the list

**Checkpoint**: US4 fully functional. All cancellation and completion flows work for all roles.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Harden the system, add missing UX touches, and validate end-to-end.

- [x] T059 [P] Add global exception handlers to `one_eye_clinic/backend/main.py`: catch `SQLAlchemyError` → 500 with generic message; ensure all 4xx responses return `{"detail": "..."}` shape per `contracts/api.md`
- [x] T060 [P] Add empty-state UI to all dashboard pages (`PatientDashboard.tsx`, `DoctorDashboard.tsx`, `StaffDashboard.tsx`): show friendly message when appointment list, patient list, or slot list is empty
- [x] T061 [P] Add loading spinners/disabled states to all form submit buttons and data-fetch operations in frontend to prevent double-submission and show feedback
- [x] T062 [P] Configure environment variables: `one_eye_clinic/backend/.env` for `JWT_SECRET_KEY`, `JWT_EXPIRY_HOURS`; `one_eye_clinic/frontend/.env` for `REACT_APP_API_BASE_URL`; update `auth_service.py` and `api.ts` to read from env
- [x] T063 Run all 10 validation scenarios from `quickstart.md` (S1–S10) and confirm each produces the expected HTTP response and UI behaviour
- [x] T064 Final smoke test: patient self-registers → logs in → books appointment → staff logs in → views patient record → doctor logs in → marks appointment complete → verify status is "completed" on patient dashboard

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately
- **Phase 2 (Foundational)**: Requires Phase 1 complete — **blocks all user stories**
- **Phase 3 (US1)**: Requires Phase 2 complete
- **Phase 4 (US5)**: Requires Phase 2 complete; can run in parallel with Phase 3
- **Phase 5 (US2)**: Requires Phase 2 complete; can run in parallel with Phase 3–4
- **Phase 6 (US3)**: Requires Phase 2 complete; depends on appointment booking logic from Phase 4 (T031)
- **Phase 7 (US4)**: Requires Phase 6 complete (cancellation extends booking logic)
- **Phase 8 (Polish)**: Requires all story phases complete

### User Story Dependencies

- **US1 (P1)**: Depends only on Phase 2
- **US5 (P2)**: Depends only on Phase 2
- **US2 (P2)**: Depends only on Phase 2
- **US3 (P3)**: Depends on Phase 2 + `appointment_service.py` from US5 (T031)
- **US4 (P4)**: Depends on US3 (slot management) + US5 (appointment service base)

### Within Each Story

- Pydantic schemas before routers
- ORM models (Phase 2) before services before routers
- Backend endpoints before frontend pages
- Shared components ([P]-marked) can be built in parallel with backend

---

## Parallel Examples

### Phase 2 Parallel Opportunities

```
Parallel group A (after T005):   T007, T008, T009, T010
Parallel group B (after T006–T011): T012, T014, T015, T016, T017, T018
```

### Phase 3 (US1) Parallel Opportunities

```
After T020 is done:   T021, T022, T023   (frontend pages, different files)
```

### Phase 4 (US5) Parallel Opportunities

```
After T029 is started:   T027, T028, T035, T036, T037   (schemas + components, different files)
```

---

## Implementation Strategy

### MVP First (US1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: US1 (Login)
4. **STOP & VALIDATE**: Staff and doctor can log in; dashboards load; invalid login rejected
5. Demo or deploy MVP

### Incremental Delivery

1. Phase 1 + Phase 2 → Foundation ready
2. Phase 3 → US1: Secure login for staff/doctor ✓
3. Phase 4 → US5: Patient self-register, book, cancel ✓
4. Phase 5 → US2: Staff manages patient records ✓
5. Phase 6 → US3: Staff creates slots + books appointments ✓
6. Phase 7 → US4: Cancellation + completion for all roles ✓
7. Phase 8 → Polished, validated, production-ready

### Parallel Team Strategy (3 developers)

After Phase 2 completes:

- **Dev A**: US1 (Phase 3) → US4 (Phase 7)
- **Dev B**: US5 (Phase 4) → US3 (Phase 6)
- **Dev C**: US2 (Phase 5) → Phase 8 polish

---

## Notes

- `[P]` tasks operate on different files — safe to parallelise within the same phase
- `[Story]` label maps every task to its user story for traceability
- Each story phase ends with a Checkpoint — validate independently before proceeding
- `clinic.db` is created automatically by SQLAlchemy on first `uvicorn` start
- Run `backend/seed.py` once after first startup to create staff and doctor accounts
- All constrained field rules reference `data-model.md` as the canonical source; do not duplicate the rules in implementation
