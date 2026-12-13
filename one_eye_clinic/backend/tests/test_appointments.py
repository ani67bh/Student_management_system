"""Tests: booking, double-booking, cancellation cut-off, completion lifecycle."""
from datetime import date, timedelta
from tests.conftest import auth, login


def _setup(client, seeded_db, days_ahead=30):
    """Seed slots and register a patient. Returns (staff_token, pat_token, slot_id, doctor_id)."""
    staff_token = login(client, "staff@test.com", "staffpass123")
    slot_date = str(date.today() + timedelta(days=days_ahead))

    # Get doctor ID
    did = client.get("/doctors", headers=auth(staff_token)).json()[0]["id"]

    # Create a slot
    client.post(f"/doctors/{did}/slots", json={"slot_date": slot_date, "start_times": ["09:00"]}, headers=auth(staff_token))
    slots = client.get(f"/doctors/{did}/slots?date={slot_date}", headers=auth(staff_token)).json()
    sid = slots[0]["id"]

    # Register patient
    client.post("/auth/register", json={
        "full_name": "Alice", "email": "alice@t.com", "password": "alicepass",
        "date_of_birth": "1992-01-01", "contact_number": "9876543210",
    })
    pat_token = login(client, "alice@t.com", "alicepass")
    return staff_token, pat_token, sid, did


def test_patient_can_book_appointment(client, seeded_db):
    staff_token, pat_token, sid, _ = _setup(client, seeded_db)
    r = client.post("/appointments", json={"timeslot_id": sid}, headers=auth(pat_token))
    assert r.status_code == 201
    assert r.json()["status"] == "scheduled"


def test_double_booking_prevented(client, seeded_db):
    staff_token, pat_token, sid, _ = _setup(client, seeded_db)
    client.post("/appointments", json={"timeslot_id": sid}, headers=auth(pat_token))
    r = client.post("/appointments", json={"timeslot_id": sid}, headers=auth(pat_token))
    assert r.status_code == 409


def test_slot_becomes_unavailable_after_booking(client, seeded_db):
    staff_token, pat_token, sid, did = _setup(client, seeded_db)
    slot_date = str(date.today() + timedelta(days=30))
    client.post("/appointments", json={"timeslot_id": sid}, headers=auth(pat_token))
    slots = client.get(f"/doctors/{did}/slots?date={slot_date}", headers=auth(pat_token)).json()
    booked_slot = next(s for s in slots if s["id"] == sid)
    assert booked_slot["is_available"] is False


def test_patient_can_see_own_appointments(client, seeded_db):
    _, pat_token, sid, _ = _setup(client, seeded_db)
    client.post("/appointments", json={"timeslot_id": sid}, headers=auth(pat_token))
    r = client.get("/appointments", headers=auth(pat_token))
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_patient_cannot_see_others_appointments(client, seeded_db):
    staff_token, pat_token, sid, did = _setup(client, seeded_db)
    client.post("/appointments", json={"timeslot_id": sid}, headers=auth(pat_token))

    # Register second patient and book a different slot
    slot_date2 = str(date.today() + timedelta(days=31))
    client.post(f"/doctors/{did}/slots", json={"slot_date": slot_date2, "start_times": ["09:00"]}, headers=auth(staff_token))
    slots2 = client.get(f"/doctors/{did}/slots?date={slot_date2}", headers=auth(staff_token)).json()

    client.post("/auth/register", json={
        "full_name": "Bob", "email": "bob@t.com", "password": "bobpass1",
        "date_of_birth": "1985-01-01", "contact_number": "1234567",
    })
    bob_token = login(client, "bob@t.com", "bobpass1")
    client.post("/appointments", json={"timeslot_id": slots2[0]["id"]}, headers=auth(bob_token))

    # Alice should only see her own appointment
    r = client.get("/appointments", headers=auth(pat_token))
    assert len(r.json()) == 1
    assert r.json()[0]["patient"]["full_name"] == "Alice"


def test_patient_can_cancel_outside_cutoff(client, seeded_db):
    _, pat_token, sid, _ = _setup(client, seeded_db, days_ahead=30)
    r_book = client.post("/appointments", json={"timeslot_id": sid}, headers=auth(pat_token))
    appt_id = r_book.json()["id"]
    r = client.put(f"/appointments/{appt_id}/cancel", headers=auth(pat_token))
    assert r.status_code == 200
    assert r.json()["status"] == "cancelled"


def test_slot_freed_after_cancellation(client, seeded_db):
    staff_token, pat_token, sid, did = _setup(client, seeded_db, days_ahead=30)
    slot_date = str(date.today() + timedelta(days=30))
    r_book = client.post("/appointments", json={"timeslot_id": sid}, headers=auth(pat_token))
    appt_id = r_book.json()["id"]
    client.put(f"/appointments/{appt_id}/cancel", headers=auth(pat_token))
    slots = client.get(f"/doctors/{did}/slots?date={slot_date}", headers=auth(pat_token)).json()
    freed = next(s for s in slots if s["id"] == sid)
    assert freed["is_available"] is True


def test_staff_can_book_for_patient(client, seeded_db):
    staff_token, pat_token, sid, _ = _setup(client, seeded_db)
    # Get patient id
    patients = client.get("/patients", headers=auth(staff_token)).json()
    pid = patients[0]["id"]
    r = client.post("/appointments", json={"timeslot_id": sid, "patient_id": pid}, headers=auth(staff_token))
    assert r.status_code == 201
    assert r.json()["status"] == "scheduled"


def test_staff_missing_patient_id_returns_422(client, seeded_db):
    staff_token, _, sid, _ = _setup(client, seeded_db)
    r = client.post("/appointments", json={"timeslot_id": sid}, headers=auth(staff_token))
    assert r.status_code == 422


def test_doctor_can_complete_own_appointment(client, seeded_db):
    staff_token, pat_token, sid, _ = _setup(client, seeded_db)
    patients = client.get("/patients", headers=auth(staff_token)).json()
    pid = patients[0]["id"]
    r_book = client.post("/appointments", json={"timeslot_id": sid, "patient_id": pid}, headers=auth(staff_token))
    appt_id = r_book.json()["id"]
    doc_token = login(client, "doctor@test.com", "doctorpass123")
    r = client.put(f"/appointments/{appt_id}/complete", headers=auth(doc_token))
    assert r.status_code == 200
    assert r.json()["status"] == "completed"


def test_cannot_cancel_completed_appointment(client, seeded_db):
    staff_token, pat_token, sid, _ = _setup(client, seeded_db)
    patients = client.get("/patients", headers=auth(staff_token)).json()
    pid = patients[0]["id"]
    r_book = client.post("/appointments", json={"timeslot_id": sid, "patient_id": pid}, headers=auth(staff_token))
    appt_id = r_book.json()["id"]
    doc_token = login(client, "doctor@test.com", "doctorpass123")
    client.put(f"/appointments/{appt_id}/complete", headers=auth(doc_token))
    r = client.put(f"/appointments/{appt_id}/cancel", headers=auth(staff_token))
    assert r.status_code == 409


def test_patient_cannot_complete_appointment(client, seeded_db):
    _, pat_token, sid, _ = _setup(client, seeded_db)
    r_book = client.post("/appointments", json={"timeslot_id": sid}, headers=auth(pat_token))
    appt_id = r_book.json()["id"]
    r = client.put(f"/appointments/{appt_id}/complete", headers=auth(pat_token))
    assert r.status_code == 403


def test_staff_sees_all_appointments(client, seeded_db):
    staff_token, pat_token, sid, _ = _setup(client, seeded_db)
    patients = client.get("/patients", headers=auth(staff_token)).json()
    pid = patients[0]["id"]
    client.post("/appointments", json={"timeslot_id": sid, "patient_id": pid}, headers=auth(staff_token))
    r = client.get("/appointments", headers=auth(staff_token))
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_booking_nonexistent_slot_returns_404(client, seeded_db):
    client.post("/auth/register", json={
        "full_name": "P", "email": "p@t.com", "password": "pass1234",
        "date_of_birth": "1990-01-01", "contact_number": "1234567",
    })
    pat_token = login(client, "p@t.com", "pass1234")
    r = client.post("/appointments", json={"timeslot_id": 9999}, headers=auth(pat_token))
    assert r.status_code == 404
