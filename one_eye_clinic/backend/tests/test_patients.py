"""Tests: patient CRUD, search, role guards."""
from tests.conftest import auth, login


def _register_patient(client, email="pat@test.com"):
    client.post("/auth/register", json={
        "full_name": "Test Patient",
        "email": email,
        "password": "patpass123",
        "date_of_birth": "1990-05-15",
        "contact_number": "9876543210",
    })


def test_staff_can_list_patients(client, seeded_db):
    _register_patient(client)
    token = login(client, "staff@test.com", "staffpass123")
    r = client.get("/patients", headers=auth(token))
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_staff_can_search_patients_by_name(client, seeded_db):
    _register_patient(client)
    token = login(client, "staff@test.com", "staffpass123")
    r = client.get("/patients?name=Test", headers=auth(token))
    assert r.status_code == 200
    assert len(r.json()) == 1

    r2 = client.get("/patients?name=nobody", headers=auth(token))
    assert r2.status_code == 200
    assert len(r2.json()) == 0


def test_patient_cannot_list_all_patients(client, seeded_db):
    _register_patient(client)
    token = login(client, "pat@test.com", "patpass123")
    r = client.get("/patients", headers=auth(token))
    assert r.status_code == 403


def test_staff_can_get_patient_by_id(client, seeded_db):
    _register_patient(client)
    staff_token = login(client, "staff@test.com", "staffpass123")
    patients = client.get("/patients", headers=auth(staff_token)).json()
    pid = patients[0]["id"]
    r = client.get(f"/patients/{pid}", headers=auth(staff_token))
    assert r.status_code == 200
    assert r.json()["full_name"] == "Test Patient"


def test_staff_can_update_patient(client, seeded_db):
    _register_patient(client)
    staff_token = login(client, "staff@test.com", "staffpass123")
    patients = client.get("/patients", headers=auth(staff_token)).json()
    pid = patients[0]["id"]
    r = client.put(f"/patients/{pid}", json={"medical_notes": "Prescribed glasses."}, headers=auth(staff_token))
    assert r.status_code == 200
    assert r.json()["medical_notes"] == "Prescribed glasses."


def test_doctor_cannot_update_patient(client, seeded_db):
    _register_patient(client)
    staff_token = login(client, "staff@test.com", "staffpass123")
    patients = client.get("/patients", headers=auth(staff_token)).json()
    pid = patients[0]["id"]
    doc_token = login(client, "doctor@test.com", "doctorpass123")
    r = client.put(f"/patients/{pid}", json={"medical_notes": "hack"}, headers=auth(doc_token))
    assert r.status_code == 403


def test_get_nonexistent_patient_returns_404(client, seeded_db):
    staff_token = login(client, "staff@test.com", "staffpass123")
    r = client.get("/patients/9999", headers=auth(staff_token))
    assert r.status_code == 404
