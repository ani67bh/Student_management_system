"""
Database-level tests: ORM models, constraints, defaults, and relationships
tested directly via SQLAlchemy sessions — no HTTP layer involved.
"""
import pytest
from datetime import date, datetime, timezone
from sqlalchemy.exc import IntegrityError

from models.user import User
from models.patient import Patient
from models.doctor import Doctor
from models.staff import Staff
from models.timeslot import TimeSlot
from models.appointment import Appointment
from services.auth_service import hash_password


# ──────────────────────────────────────────────────────────────────────────────
# helpers
# ──────────────────────────────────────────────────────────────────────────────

def make_user(db, email="u@test.com", role="patient"):
    u = User(email=email, password_hash=hash_password("pass1234"), role=role)
    db.add(u)
    db.flush()
    return u


def make_doctor(db, email="doc@test.com"):
    u = make_user(db, email=email, role="doctor")
    d = Doctor(user_id=u.id, full_name="Dr. Test", specialization="Ophthalmologist")
    db.add(d)
    db.flush()
    return d


def make_patient(db, email="pat@test.com"):
    u = make_user(db, email=email, role="patient")
    p = Patient(
        user_id=u.id,
        full_name="Test Patient",
        date_of_birth=date(1990, 5, 15),
        contact_number="9876543210",
    )
    db.add(p)
    db.flush()
    return p


def make_slot(db, doctor_id, slot_date=None, start_time="09:00"):
    slot = TimeSlot(
        doctor_id=doctor_id,
        slot_date=slot_date or date(2027, 6, 1),
        start_time=start_time,
    )
    db.add(slot)
    db.flush()
    return slot


# ──────────────────────────────────────────────────────────────────────────────
# User model
# ──────────────────────────────────────────────────────────────────────────────

class TestUserModel:
    def test_user_created_with_correct_fields(self, db):
        u = make_user(db, email="x@test.com", role="staff")
        db.commit()
        fetched = db.get(User, u.id)
        assert fetched.email == "x@test.com"
        assert fetched.role == "staff"
        assert fetched.is_active is True

    def test_is_active_defaults_to_true(self, db):
        u = User(email="a@test.com", password_hash="h", role="patient")
        db.add(u)
        db.commit()
        assert db.get(User, u.id).is_active is True

    def test_created_at_auto_set(self, db):
        u = make_user(db)
        db.commit()
        assert db.get(User, u.id).created_at is not None

    def test_email_uniqueness_enforced(self, db):
        make_user(db, email="dup@test.com")
        db.commit()
        db.add(User(email="dup@test.com", password_hash="h", role="staff"))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

    def test_duplicate_email_different_roles_still_rejected(self, db):
        make_user(db, email="same@test.com", role="patient")
        db.commit()
        db.add(User(email="same@test.com", password_hash="h", role="doctor"))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


# ──────────────────────────────────────────────────────────────────────────────
# Patient model
# ──────────────────────────────────────────────────────────────────────────────

class TestPatientModel:
    def test_patient_linked_to_user(self, db):
        p = make_patient(db)
        db.commit()
        assert p.user is not None
        assert p.user.role == "patient"

    def test_user_to_patient_backref(self, db):
        p = make_patient(db)
        db.commit()
        user = db.get(User, p.user_id)
        assert user.patient.id == p.id

    def test_patient_user_id_unique(self, db):
        p = make_patient(db)
        db.commit()
        db.add(Patient(user_id=p.user_id, full_name="Dup", date_of_birth=date(1990, 1, 1), contact_number="1234567"))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

    def test_medical_notes_nullable(self, db):
        p = make_patient(db)
        db.commit()
        assert db.get(Patient, p.id).medical_notes is None


# ──────────────────────────────────────────────────────────────────────────────
# Doctor model
# ──────────────────────────────────────────────────────────────────────────────

class TestDoctorModel:
    def test_doctor_linked_to_user(self, db):
        d = make_doctor(db)
        db.commit()
        assert d.user.role == "doctor"

    def test_doctor_has_empty_slots_initially(self, db):
        d = make_doctor(db)
        db.commit()
        assert db.get(Doctor, d.id).time_slots == []

    def test_doctor_has_empty_appointments_initially(self, db):
        d = make_doctor(db)
        db.commit()
        assert db.get(Doctor, d.id).appointments == []


# ──────────────────────────────────────────────────────────────────────────────
# Staff model
# ──────────────────────────────────────────────────────────────────────────────

class TestStaffModel:
    def test_staff_created_and_linked(self, db):
        u = make_user(db, email="s@test.com", role="staff")
        s = Staff(user_id=u.id, full_name="Clinic Staff")
        db.add(s)
        db.commit()
        assert db.get(Staff, s.id).full_name == "Clinic Staff"
        assert db.get(Staff, s.id).user.email == "s@test.com"

    def test_staff_user_id_unique(self, db):
        u = make_user(db, email="s2@test.com", role="staff")
        db.add(Staff(user_id=u.id, full_name="S1"))
        db.commit()
        db.add(Staff(user_id=u.id, full_name="S2"))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


# ──────────────────────────────────────────────────────────────────────────────
# TimeSlot model
# ──────────────────────────────────────────────────────────────────────────────

class TestTimeSlotModel:
    def test_slot_is_available_by_default(self, db):
        d = make_doctor(db)
        db.commit()
        s = make_slot(db, d.id)
        db.commit()
        assert db.get(TimeSlot, s.id).is_available is True

    def test_slot_linked_to_doctor(self, db):
        d = make_doctor(db)
        db.commit()
        s = make_slot(db, d.id)
        db.commit()
        slot = db.get(TimeSlot, s.id)
        assert slot.doctor_id == d.id
        # slot appears in the doctor's time_slots collection
        assert slot in db.get(Doctor, d.id).time_slots

    def test_duplicate_slot_raises_integrity_error(self, db):
        d = make_doctor(db)
        db.commit()
        make_slot(db, d.id, slot_date=date(2027, 6, 1), start_time="09:00")
        db.commit()
        db.add(TimeSlot(doctor_id=d.id, slot_date=date(2027, 6, 1), start_time="09:00"))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

    def test_same_time_different_doctors_allowed(self, db):
        d1 = make_doctor(db, email="d1@test.com")
        d2 = make_doctor(db, email="d2@test.com")
        db.commit()
        make_slot(db, d1.id, slot_date=date(2027, 6, 1), start_time="09:00")
        make_slot(db, d2.id, slot_date=date(2027, 6, 1), start_time="09:00")
        db.commit()
        assert db.query(TimeSlot).count() == 2

    def test_same_doctor_different_dates_allowed(self, db):
        d = make_doctor(db)
        db.commit()
        make_slot(db, d.id, slot_date=date(2027, 6, 1), start_time="09:00")
        make_slot(db, d.id, slot_date=date(2027, 6, 2), start_time="09:00")
        db.commit()
        assert db.query(TimeSlot).filter_by(doctor_id=d.id).count() == 2

    def test_same_doctor_same_date_different_times_allowed(self, db):
        d = make_doctor(db)
        db.commit()
        make_slot(db, d.id, slot_date=date(2027, 6, 1), start_time="09:00")
        make_slot(db, d.id, slot_date=date(2027, 6, 1), start_time="09:30")
        db.commit()
        assert db.query(TimeSlot).filter_by(doctor_id=d.id).count() == 2


# ──────────────────────────────────────────────────────────────────────────────
# Appointment model
# ──────────────────────────────────────────────────────────────────────────────

class TestAppointmentModel:
    def _book(self, db):
        """Helper: create a doctor, patient, slot, and appointment."""
        d = make_doctor(db)
        p = make_patient(db)
        db.commit()
        s = make_slot(db, d.id)
        db.commit()
        appt = Appointment(patient_id=p.id, doctor_id=d.id, timeslot_id=s.id)
        db.add(appt)
        db.commit()
        return appt, d, p, s

    def test_appointment_status_defaults_to_scheduled(self, db):
        appt, _, _, _ = self._book(db)
        assert db.get(Appointment, appt.id).status == "scheduled"

    def test_booked_at_auto_set(self, db):
        appt, _, _, _ = self._book(db)
        assert db.get(Appointment, appt.id).booked_at is not None

    def test_cancelled_at_and_completed_at_null_by_default(self, db):
        appt, _, _, _ = self._book(db)
        fetched = db.get(Appointment, appt.id)
        assert fetched.cancelled_at is None
        assert fetched.completed_at is None

    def test_appointment_relationships_load(self, db):
        appt, d, p, s = self._book(db)
        fetched = db.get(Appointment, appt.id)
        assert fetched.patient.id == p.id
        assert fetched.doctor.id == d.id
        assert fetched.timeslot.id == s.id

    def test_one_appointment_per_slot_enforced(self, db):
        d = make_doctor(db)
        p1 = make_patient(db, email="p1@test.com")
        p2 = make_patient(db, email="p2@test.com")
        db.commit()
        s = make_slot(db, d.id)
        db.commit()
        db.add(Appointment(patient_id=p1.id, doctor_id=d.id, timeslot_id=s.id))
        db.commit()
        db.add(Appointment(patient_id=p2.id, doctor_id=d.id, timeslot_id=s.id))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

    def test_status_transition_to_cancelled(self, db):
        appt, _, _, _ = self._book(db)
        fetched = db.get(Appointment, appt.id)
        fetched.status = "cancelled"
        fetched.cancelled_at = datetime.now(timezone.utc)
        db.commit()
        updated = db.get(Appointment, appt.id)
        assert updated.status == "cancelled"
        assert updated.cancelled_at is not None

    def test_status_transition_to_completed(self, db):
        appt, _, _, _ = self._book(db)
        fetched = db.get(Appointment, appt.id)
        fetched.status = "completed"
        fetched.completed_at = datetime.now(timezone.utc)
        db.commit()
        updated = db.get(Appointment, appt.id)
        assert updated.status == "completed"
        assert updated.completed_at is not None

    def test_patient_appointments_backref(self, db):
        appt, _, p, _ = self._book(db)
        patient = db.get(Patient, p.id)
        assert any(a.id == appt.id for a in patient.appointments)

    def test_doctor_appointments_backref(self, db):
        appt, d, _, _ = self._book(db)
        doctor = db.get(Doctor, d.id)
        assert any(a.id == appt.id for a in doctor.appointments)
