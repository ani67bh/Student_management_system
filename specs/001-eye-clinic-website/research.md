# Research: Eye Clinic Website — Iteration 1

**Date**: 2026-12-12 | **Phase**: 0

## Decision Log

---

### 1. Frontend Framework

**Decision**: React 18 SPA with React Router v6

**Rationale**: Three distinct role dashboards (Patient, Doctor, Staff) require independent routing and isolated component trees. React Router v6's nested routes and `<Outlet>` pattern map cleanly onto role-based layouts. Streamlit was rejected because it cannot support multi-role JWT routing without significant workarounds.

**Alternatives considered**: Streamlit (rejected — Python-only, poor multi-role routing), Next.js (rejected — SSR adds complexity for iteration 1; pure SPA is sufficient).

---

### 2. JWT Authentication Strategy

**Decision**: Single JWT token per user, role embedded as a claim; short-lived access tokens (8 hours) stored in `localStorage`; no refresh token in iteration 1.

**Rationale**: Three roles (doctor/staff/patient) are encoded in the `role` claim. Backend enforces role guards on every protected endpoint. `localStorage` is acceptable for a desktop-first internal clinic tool; HttpOnly cookies would be preferable in a public production deployment but add backend complexity beyond iteration 1 scope.

**Alternatives considered**: Session cookies (rejected — stateful, complicates horizontal scale), refresh tokens (deferred to iteration 2).

---

### 3. Database ORM

**Decision**: SQLAlchemy 2.x with SQLite; synchronous session for iteration 1.

**Rationale**: SQLAlchemy's declarative models give clean migration path to PostgreSQL if needed in a future iteration. Synchronous session avoids async SQLite driver complexity (aiosqlite + greenlets) while keeping the codebase simple. SQLite is single-writer; at <50 concurrent users this is not a bottleneck.

**Alternatives considered**: raw `sqlite3` (rejected — no ORM means manual query building and no migration story), `databases` async library (rejected — adds complexity without benefit at this scale), Tortoise ORM (rejected — less ecosystem support).

---

### 4. Password Hashing

**Decision**: `passlib` with `bcrypt` backend.

**Rationale**: bcrypt is the industry standard for password hashing. `passlib` provides a stable abstraction over multiple backends. If bcrypt is unavailable on the deployment Python version, `sha256_crypt` is the fallback (consistent with the existing student management system).

**Alternatives considered**: `sha256_crypt` (available as fallback per existing project pattern), `argon2` (more secure but requires separate `argon2-cffi` dependency).

---

### 5. Time Slot Model

**Decision**: Staff define a date + start time for each available 30-minute slot per doctor. The system stores individual `TimeSlot` rows (one per 30-minute block). No slot auto-generation from a range — staff create slots explicitly.

**Rationale**: Explicit slot rows make availability queries trivial (`WHERE is_available = 1 AND slot_date = ?`). Auto-generation from time ranges (e.g., 9am–5pm) adds a slot-generation service with more edge cases. For a small clinic, staff creating explicit slots is acceptable.

**Alternatives considered**: Range-based schedule with on-the-fly slot generation (deferred — more complex, can be added in iteration 2).

---

### 6. Concurrent Booking Protection

**Decision**: SQLite row-level locking via `SELECT ... FOR UPDATE` equivalent. Use a database-level `UNIQUE` constraint on `(doctor_id, slot_date, start_time)` in `time_slots` and ensure `appointment.timeslot_id` is UNIQUE. Transactions wrap the check-and-book operation.

**Rationale**: SQLite serialises writes at the database level, so concurrent booking of the same slot is naturally prevented as long as the booking logic is wrapped in a single transaction that checks availability and inserts atomically.

**Alternatives considered**: Application-level locking (rejected — not safe across multiple worker processes), Redis distributed lock (overkill for iteration 1 at this scale).

---

### 7. Cancellation Cut-off Enforcement

**Decision**: Backend enforces the 2-hour rule; frontend hides/disables the cancel button as a UX aid only. The API returns HTTP 422 with a clear message if a patient attempts to cancel within 2 hours. Staff bypass the cut-off (no time check on staff cancellation endpoints).

**Rationale**: Frontend-only enforcement can be bypassed by direct API calls. Backend is the authoritative gate. Frontend check improves UX by hiding the button before the user hits an error.

---

### 8. React State Management

**Decision**: React Context API for authentication state; local component state + SWR (or React Query) for server data. No Redux.

**Rationale**: The app has limited global state (auth token + current user). Context is sufficient. SWR provides automatic cache invalidation and refetching after mutations, which satisfies SC-006 ("status changes reflected immediately without page refresh").

**Alternatives considered**: Redux (rejected — overkill for this scope), Zustand (viable alternative if Context proves insufficient).

---

## Resolved NEEDS CLARIFICATION Items

All NEEDS CLARIFICATION markers were resolved during `/speckit-clarify`. No outstanding unknowns.
