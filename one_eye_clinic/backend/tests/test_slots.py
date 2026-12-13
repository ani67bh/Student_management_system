"""Tests: time slot creation, deletion, duplicate prevention, past-date guard."""
from datetime import date, timedelta
from tests.conftest import auth, login


def _get_doctor_id(client, staff_token):
    r = client.get("/doctors", headers=auth(staff_token))
    return r.json()[0]["id"]


def _future_date(days=5):
    return str(date.today() + timedelta(days=days))


def test_staff_can_create_slots(client, seeded_db):
    token = login(client, "staff@test.com", "staffpass123")
    did = _get_doctor_id(client, token)
    r = client.post(f"/doctors/{did}/slots", json={
        "slot_date": _future_date(),
        "start_times": ["09:00", "09:30", "10:00"],
    }, headers=auth(token))
    assert r.status_code == 201
    assert r.json()["created"] == 3
    assert r.json()["skipped_duplicates"] == 0


def test_duplicate_slots_are_skipped(client, seeded_db):
    token = login(client, "staff@test.com", "staffpass123")
    did = _get_doctor_id(client, token)
    slot_date = _future_date()
    client.post(f"/doctors/{did}/slots", json={"slot_date": slot_date, "start_times": ["09:00"]}, headers=auth(token))
    r = client.post(f"/doctors/{did}/slots", json={"slot_date": slot_date, "start_times": ["09:00", "09:30"]}, headers=auth(token))
    assert r.status_code == 201
    assert r.json()["skipped_duplicates"] == 1
    assert r.json()["created"] == 1


def test_cannot_create_slots_in_past(client, seeded_db):
    token = login(client, "staff@test.com", "staffpass123")
    did = _get_doctor_id(client, token)
    past = str(date.today() - timedelta(days=1))
    r = client.post(f"/doctors/{did}/slots", json={"slot_date": past, "start_times": ["09:00"]}, headers=auth(token))
    assert r.status_code == 400


def test_non_30min_boundary_rejected(client, seeded_db):
    token = login(client, "staff@test.com", "staffpass123")
    did = _get_doctor_id(client, token)
    r = client.post(f"/doctors/{did}/slots", json={
        "slot_date": _future_date(),
        "start_times": ["09:15"],  # not on 30-min boundary
    }, headers=auth(token))
    assert r.status_code == 422


def test_patient_cannot_create_slots(client, seeded_db):
    client.post("/auth/register", json={
        "full_name": "P", "email": "p@t.com", "password": "pass1234",
        "date_of_birth": "1990-01-01", "contact_number": "1234567",
    })
    pat_token = login(client, "p@t.com", "pass1234")
    staff_token = login(client, "staff@test.com", "staffpass123")
    did = _get_doctor_id(client, staff_token)
    r = client.post(f"/doctors/{did}/slots", json={"slot_date": _future_date(), "start_times": ["09:00"]},
                    headers=auth(pat_token))
    assert r.status_code == 403


def test_staff_can_delete_available_slot(client, seeded_db):
    token = login(client, "staff@test.com", "staffpass123")
    did = _get_doctor_id(client, token)
    slot_date = _future_date()
    client.post(f"/doctors/{did}/slots", json={"slot_date": slot_date, "start_times": ["09:00"]}, headers=auth(token))
    slots = client.get(f"/doctors/{did}/slots?date={slot_date}", headers=auth(token)).json()
    sid = slots[0]["id"]
    r = client.delete(f"/doctors/{did}/slots/{sid}", headers=auth(token))
    assert r.status_code == 204


def test_cannot_delete_booked_slot(client, seeded_db):
    staff_token = login(client, "staff@test.com", "staffpass123")
    did = _get_doctor_id(client, staff_token)
    slot_date = _future_date(30)
    client.post(f"/doctors/{did}/slots", json={"slot_date": slot_date, "start_times": ["10:00"]}, headers=auth(staff_token))

    # Register patient and book the slot
    client.post("/auth/register", json={
        "full_name": "P", "email": "p@t.com", "password": "pass1234",
        "date_of_birth": "1990-01-01", "contact_number": "1234567",
    })
    pat_token = login(client, "p@t.com", "pass1234")
    slots = client.get(f"/doctors/{did}/slots?date={slot_date}", headers=auth(pat_token)).json()
    sid = slots[0]["id"]
    client.post("/appointments", json={"timeslot_id": sid}, headers=auth(pat_token))

    r = client.delete(f"/doctors/{did}/slots/{sid}", headers=auth(staff_token))
    assert r.status_code == 409


def test_get_slots_returns_all_for_date(client, seeded_db):
    token = login(client, "staff@test.com", "staffpass123")
    did = _get_doctor_id(client, token)
    slot_date = _future_date()
    client.post(f"/doctors/{did}/slots", json={"slot_date": slot_date, "start_times": ["09:00", "09:30"]}, headers=auth(token))
    r = client.get(f"/doctors/{did}/slots?date={slot_date}", headers=auth(token))
    assert r.status_code == 200
    assert len(r.json()) == 2
