# Feature Specification: Eye Clinic Website — Iteration 1

**Feature Branch**: `001-eye-clinic-website`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User description: "Clinic website with patient information, doctor and staff login, patient appointment dashboard with book and cancel option. Technologies: FastAPI, Pydantic, Streamlit/React, SQLite."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Doctor & Staff Secure Login (Priority: P1)

A doctor or staff member opens the clinic website and logs in with their credentials. Based on their role, they see a role-appropriate dashboard — doctors see their scheduled appointments and assigned patients; staff see all appointments and can manage patient records.

**Why this priority**: Without authenticated access, no other clinic functionality is accessible or safe. This is the entry point for all users.

**Independent Test**: Can be fully tested by creating doctor and staff accounts, logging in with each, and confirming each sees only role-appropriate data. Delivers a working, secured login gateway.

**Acceptance Scenarios**:

1. **Given** a registered doctor account exists, **When** the doctor enters valid credentials, **Then** the system grants access and displays the doctor's appointment dashboard.
2. **Given** a registered staff account exists, **When** the staff member enters valid credentials, **Then** the system grants access and displays the full appointment management view.
3. **Given** an invalid password is entered, **When** the user submits the login form, **Then** the system rejects the attempt with a clear error message and does not grant access.
4. **Given** a logged-in user, **When** the user logs out, **Then** the session is terminated and the login screen is shown.
5. **Given** a doctor viewing a scheduled appointment on their dashboard, **When** they click "Mark as Completed" after the patient visit, **Then** the appointment status changes to "Completed" and can no longer be cancelled.

---

### User Story 2 - Patient Information Management (Priority: P2)

A staff member can add new patients to the system, view existing patient records, and update patient details. Doctors can view patient records for their appointments.

**Why this priority**: Patient records are the foundation for scheduling; appointments cannot be booked without a registered patient.

**Independent Test**: Can be tested independently by adding, viewing, and editing patient records through the staff dashboard without involving appointments.

**Acceptance Scenarios**:

1. **Given** a logged-in staff member, **When** they submit a new patient form with valid details, **Then** a new patient record is created and appears in the patient list.
2. **Given** a logged-in staff member, **When** they search for a patient by name, **Then** matching patient records are displayed.
3. **Given** a logged-in doctor, **When** they view a patient record, **Then** they can see the patient's details but cannot modify them.
4. **Given** a staff member editing a patient record, **When** they submit updated information, **Then** the record reflects the changes immediately.

---

### User Story 3 - Appointment Booking (Priority: P3)

A staff member opens the appointment dashboard, selects a patient and a doctor, picks an available date and time slot, and confirms the booking. The appointment appears on both the staff dashboard and the relevant doctor's view.

**Why this priority**: Core clinical workflow — without booking, the appointment system has no data to operate on.

**Independent Test**: Can be tested by booking an appointment for an existing patient with an available doctor and confirming it appears in the appointments list.

**Acceptance Scenarios**:

1. **Given** a logged-in staff member, **When** they select a patient, a doctor, and an available time slot and confirm, **Then** a new appointment is created with status "Scheduled".
2. **Given** a time slot already booked for a doctor, **When** another booking is attempted for the same slot, **Then** the system rejects it with a conflict message.
3. **Given** a newly booked appointment, **When** the assigned doctor logs in, **Then** the appointment appears on their dashboard.

---

### User Story 4 - Appointment Cancellation (Priority: P4)

A staff member or doctor can cancel a scheduled appointment. The slot becomes available again for future bookings.

**Why this priority**: Cancellations are a routine clinical need; without this, the schedule cannot be managed accurately.

**Independent Test**: Can be tested by cancelling an existing appointment and confirming its status changes to "Cancelled" and the slot is freed.

**Acceptance Scenarios**:

1. **Given** a scheduled appointment, **When** a staff member cancels it, **Then** its status changes to "Cancelled" and the time slot is released.
2. **Given** a scheduled appointment, **When** a doctor cancels it from their dashboard, **Then** its status changes to "Cancelled".
3. **Given** an already-cancelled appointment, **When** a user attempts to cancel it again, **Then** the system shows a message that it is already cancelled.

---

### User Story 5 - Patient Self-Service Booking & Cancellation (Priority: P2)

A registered patient logs in to the clinic website, views their upcoming appointments, books a new appointment by selecting a doctor and available slot, and can cancel an existing one — all without involving clinic staff.

**Why this priority**: Core requirement confirmed by user — the patient appointment dashboard is a first-class feature of iteration 1.

**Independent Test**: Can be tested by logging in as a patient, booking a new appointment, confirming it appears on the dashboard, then cancelling it and confirming the status updates.

**Acceptance Scenarios**:

1. **Given** a registered patient account exists, **When** the patient logs in with valid credentials, **Then** the system grants access and displays the patient's appointment dashboard.
2. **Given** a logged-in patient, **When** they select a doctor and an available slot and confirm, **Then** a new appointment is created with status "Scheduled" and appears on their dashboard.
3. **Given** a logged-in patient with a scheduled appointment, **When** they cancel it, **Then** the appointment status changes to "Cancelled" and the slot is freed.
4. **Given** a logged-in patient, **When** they view their dashboard, **Then** they can only see their own appointments, not those of other patients.

---

### Edge Cases

- What happens when a doctor has no available slots for the selected date?
- What happens when a patient tries to cancel an appointment within the 2-hour cut-off window? (Cancel button is hidden/disabled; a message explains why.)
- How does the system handle login attempts after multiple consecutive failures?
- What if a patient record is searched and no match is found?
- What happens if two staff members try to book the same slot simultaneously?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow doctors and staff to log in with username and password credentials.
- **FR-002**: System MUST enforce role-based access — doctors can view patients and their own appointments; staff can manage all patients and all appointments.
- **FR-003**: Staff MUST be able to create, view, and update patient records containing name, date of birth, contact number, email, and medical notes.
- **FR-004**: Staff MUST be able to search for patients by name.
- **FR-005**: System MUST display a list of available time slots for a given doctor and date when booking an appointment.
- **FR-006**: Staff MUST be able to book an appointment by selecting a patient, a doctor, and an available time slot.
- **FR-007**: System MUST prevent double-booking of the same doctor's time slot.
- **FR-008**: Staff and doctors MUST be able to cancel a scheduled appointment.
- **FR-008a**: Doctors MUST be able to mark a scheduled appointment as "Completed" from their dashboard after the patient visit; only doctors can trigger this status transition.
- **FR-009**: System MUST display appointment status (Scheduled / Cancelled / Completed).
- **FR-010**: Doctors MUST see only their own appointments on their dashboard.
- **FR-011**: Staff MUST see all appointments across all doctors on their dashboard.
- **FR-012**: System MUST reject login attempts with invalid credentials and display a user-friendly error.
- **FR-013**: Any visitor MUST be able to self-register as a patient via a public registration page by providing their name, email, contact number, and date of birth; the account is immediately active upon submission.
- **FR-014**: Patients MUST be able to log in and access a personal appointment dashboard showing only their own appointments.
- **FR-015**: Patients MUST be able to book an appointment by selecting a doctor and an available time slot from their dashboard.
- **FR-016**: Patients MUST be able to cancel their own scheduled appointments from their dashboard, provided the appointment is more than 2 hours away; the cancel option is hidden or disabled within the 2-hour window. Staff can cancel any appointment regardless of the cut-off.
- **FR-017**: System MUST ensure patients cannot view or modify other patients' records or appointments.

### Key Entities *(include if feature involves data)*

- **Patient**: Full name, date of birth, contact number, email, medical notes; has a login account; can self-book and cancel their own appointments.
- **Doctor**: Full name, specialization; associated with one or more available time slots per day.
- **Staff**: Full name, username; role-based access to all clinic data.
- **Appointment**: Links one patient to one doctor for a specific date and time; has a status (Scheduled / Cancelled / Completed).
- **TimeSlot**: A 30-minute block associated with a doctor on a specific date; has a start time and a status of available or booked. Staff create time slots per doctor per day; the system auto-generates 30-minute increments within those blocks.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Doctors and staff can log in and reach their dashboard in under 5 seconds on a standard connection.
- **SC-002**: Staff can locate a patient record by name in under 10 seconds.
- **SC-003**: Staff can complete an appointment booking (patient selected → slot chosen → confirmed) in under 2 minutes.
- **SC-004**: Appointment cancellation can be completed in under 30 seconds.
- **SC-005**: Double-booking of a doctor's slot is prevented 100% of the time.
- **SC-006**: All appointment status changes are reflected immediately upon action with no page refresh required.

## Clarifications

### Session 2026-12-12

- Q: Which frontend framework should this system use — Streamlit or React? → A: React — full SPA for multi-role routing and patient-facing self-service UX.
- Q: How does a new patient get an account — self-register or staff-created? → A: Self-registration — patient fills a public registration form; account is immediately active.
- Q: Who marks an appointment as "Completed" and when? → A: Doctor marks it complete — after the visit, the doctor clicks "Mark as Completed" on their dashboard.
- Q: Can a patient cancel at any time, or is there a minimum notice period? → A: 2-hour cut-off — patients cannot cancel within 2 hours of the appointment time; only staff can cancel inside the window.
- Q: What is the structure of a doctor's time slots? → A: Fixed 30-minute slots — staff defines which 30-min blocks are open for each doctor each day.

## Assumptions

- **Technology stack**: FastAPI + Pydantic (backend API), React (frontend SPA), SQLite (relational data storage) — as specified by the user for iteration 1. Streamlit is excluded; React was chosen to support multi-role routing and patient-facing self-service UX.
- **Patient access**: Patients have their own login accounts and can self-book and cancel their appointments via the patient dashboard. Staff can also manage appointments on behalf of patients.
- **Doctor availability**: Staff manually define available time ranges per doctor per day; the system divides these into 30-minute slots. No automated schedule generation in iteration 1.
- **Notifications**: Email or SMS notifications to patients are out of scope for iteration 1.
- **Payment**: Billing and payment processing are out of scope for iteration 1.
- **Multi-clinic**: System serves a single clinic location in iteration 1.
- **Mobile**: Mobile responsiveness is a best-effort goal; a desktop-first layout is acceptable for iteration 1.
