"""Tests: authentication — register, login, /me, error cases."""
from tests.conftest import auth, login


def test_patient_self_register(client):
    r = client.post("/auth/register", json={
        "full_name": "Alice Smith",
        "email": "alice@test.com",
        "password": "alicepass",
        "date_of_birth": "1992-03-10",
        "contact_number": "9876543210",
    })
    assert r.status_code == 201
    data = r.json()
    assert data["role"] == "patient"
    assert data["full_name"] == "Alice Smith"
    assert data["email"] == "alice@test.com"


def test_register_duplicate_email(client):
    payload = {
        "full_name": "Alice",
        "email": "dup@test.com",
        "password": "alicepass",
        "date_of_birth": "1992-03-10",
        "contact_number": "9876543210",
    }
    client.post("/auth/register", json=payload)
    r = client.post("/auth/register", json=payload)
    assert r.status_code == 400
    assert "already registered" in r.json()["detail"].lower()


def test_register_short_password(client):
    r = client.post("/auth/register", json={
        "full_name": "Bob",
        "email": "bob@test.com",
        "password": "short",
        "date_of_birth": "1990-01-01",
        "contact_number": "1234567",
    })
    assert r.status_code == 422


def test_register_invalid_contact_number(client):
    r = client.post("/auth/register", json={
        "full_name": "Bob",
        "email": "bob@test.com",
        "password": "password123",
        "date_of_birth": "1990-01-01",
        "contact_number": "123",  # too short
    })
    assert r.status_code == 422


def test_register_future_dob(client):
    r = client.post("/auth/register", json={
        "full_name": "Future",
        "email": "future@test.com",
        "password": "password123",
        "date_of_birth": "2099-01-01",
        "contact_number": "1234567890",
    })
    assert r.status_code == 422


def test_login_staff(client, seeded_db):
    r = client.post("/auth/login", json={"email": "staff@test.com", "password": "staffpass123"})
    assert r.status_code == 200
    data = r.json()
    assert data["role"] == "staff"
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_doctor(client, seeded_db):
    r = client.post("/auth/login", json={"email": "doctor@test.com", "password": "doctorpass123"})
    assert r.status_code == 200
    assert r.json()["role"] == "doctor"


def test_login_invalid_password(client, seeded_db):
    r = client.post("/auth/login", json={"email": "staff@test.com", "password": "wrongpass"})
    assert r.status_code == 401


def test_login_unknown_email(client, seeded_db):
    r = client.post("/auth/login", json={"email": "nobody@test.com", "password": "anypass"})
    assert r.status_code == 401


def test_me_returns_current_user(client, seeded_db):
    token = login(client, "staff@test.com", "staffpass123")
    r = client.get("/auth/me", headers=auth(token))
    assert r.status_code == 200
    data = r.json()
    assert data["email"] == "staff@test.com"
    assert data["role"] == "staff"


def test_me_requires_auth(client):
    r = client.get("/auth/me")
    assert r.status_code in (401, 403)  # HTTPBearer returns 403 on older FastAPI, 401 on newer
