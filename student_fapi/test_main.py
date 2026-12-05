"""
Pytest suite for the Student Management FastAPI backend.

Covers:
  - Happy path CRUD
  - Invalid data (age, email, gender, contact, blank fields)
  - Duplicate students (ID and email)
  - Missing records (404 cases)
  - Stats and search endpoints
"""

import json
import pytest
from fastapi.testclient import TestClient

import main


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def client(tmp_path, monkeypatch):
    """Fresh empty data file for every test."""
    data_file = tmp_path / "students.json"
    data_file.write_text("[]")
    monkeypatch.setattr(main, "DATA_FILE", str(data_file))
    return TestClient(main.app)


@pytest.fixture
def seeded_client(tmp_path, monkeypatch):
    """Client pre-loaded with two students."""
    data_file = tmp_path / "students.json"
    data_file.write_text(json.dumps([
        {"id": 1, "name": "Asha Verma", "age": 21, "course": "AI",
         "email": "asha@test.com", "contact": "9876543210",
         "city": "Mumbai", "gender": "Female"},
        {"id": 2, "name": "Ravi Kumar", "age": 24, "course": "Data Science",
         "email": "ravi@test.com", "contact": "9123456789",
         "city": "Delhi", "gender": "Male"},
    ]))
    monkeypatch.setattr(main, "DATA_FILE", str(data_file))
    return TestClient(main.app)


# Base valid student payload — override fields in individual tests
BASE = {
    "id": 1,
    "name": "Test Student",
    "age": 20,
    "email": "student@test.com",
    "contact": "9000000000",
    "course": "AI",
    "city": "Pune",
    "gender": "Male",
}


def make(**overrides):
    return {**BASE, **overrides}


# ---------------------------------------------------------------------------
# Happy path — Create
# ---------------------------------------------------------------------------

class TestCreateStudent:
    def test_add_returns_201(self, client):
        r = client.post("/students", json=BASE)
        assert r.status_code == 201

    def test_add_echoes_all_fields(self, client):
        r = client.post("/students", json=BASE)
        s = r.json()["student"]
        for field in ("id", "name", "age", "email", "contact", "course", "city", "gender"):
            assert field in s

    def test_add_female_gender(self, client):
        r = client.post("/students", json=make(gender="Female"))
        assert r.status_code == 201

    def test_add_other_gender(self, client):
        r = client.post("/students", json=make(gender="Other"))
        assert r.status_code == 201


# ---------------------------------------------------------------------------
# Happy path — Read / Search / Stats
# ---------------------------------------------------------------------------

class TestReadStudents:
    def test_get_all_returns_list(self, seeded_client):
        r = seeded_client.get("/students")
        assert r.status_code == 200
        assert len(r.json()) == 2

    def test_get_by_id(self, seeded_client):
        r = seeded_client.get("/students/1")
        assert r.status_code == 200
        assert r.json()["name"] == "Asha Verma"

    def test_search_partial_name(self, seeded_client):
        r = seeded_client.get("/students/search", params={"name": "asha"})
        assert r.status_code == 200
        assert len(r.json()) == 1

    def test_search_case_insensitive(self, seeded_client):
        r = seeded_client.get("/students/search", params={"name": "RAVI"})
        assert r.status_code == 200
        assert r.json()[0]["name"] == "Ravi Kumar"

    def test_filter_by_course(self, seeded_client):
        r = seeded_client.get("/students", params={"course": "AI"})
        assert r.status_code == 200
        assert all(s["course"] == "AI" for s in r.json())

    def test_stats_returns_expected_keys(self, seeded_client):
        r = seeded_client.get("/students/stats")
        assert r.status_code == 200
        data = r.json()
        for key in ("total_students", "average_age", "students_per_course",
                    "students_per_gender", "students_per_city"):
            assert key in data

    def test_stats_total_count(self, seeded_client):
        r = seeded_client.get("/students/stats")
        assert r.json()["total_students"] == 2


# ---------------------------------------------------------------------------
# Happy path — Update & Delete
# ---------------------------------------------------------------------------

class TestUpdateStudent:
    def test_update_returns_200(self, seeded_client):
        payload = make(id=1, name="Asha Updated", age=22,
                       email="asha@test.com", gender="Female",
                       city="Chennai", course="AI")
        r = seeded_client.put("/students/1", json=payload)
        assert r.status_code == 200

    def test_update_persists_new_name(self, seeded_client):
        payload = make(id=1, name="Asha Updated", age=22,
                       email="asha@test.com", gender="Female",
                       city="Chennai", course="AI")
        seeded_client.put("/students/1", json=payload)
        r = seeded_client.get("/students/1")
        assert r.json()["name"] == "Asha Updated"


class TestDeleteStudent:
    def test_delete_returns_200(self, seeded_client):
        r = seeded_client.delete("/students/1")
        assert r.status_code == 200

    def test_delete_removes_record(self, seeded_client):
        seeded_client.delete("/students/1")
        r = seeded_client.get("/students")
        assert all(s["id"] != 1 for s in r.json())

    def test_delete_all(self, seeded_client):
        r = seeded_client.delete("/students")
        assert r.status_code == 200
        assert seeded_client.get("/students").json() == []


# ---------------------------------------------------------------------------
# Duplicate students
# ---------------------------------------------------------------------------

class TestDuplicates:
    def test_duplicate_id_rejected(self, client):
        client.post("/students", json=BASE)
        r = client.post("/students", json=BASE)
        assert r.status_code == 400
        assert "already exists" in r.json()["detail"].lower()

    def test_duplicate_email_rejected(self, client):
        client.post("/students", json=BASE)
        r = client.post("/students", json=make(id=2))   # same email, different id
        assert r.status_code == 400
        assert "email" in r.json()["detail"].lower()

    def test_duplicate_email_case_insensitive(self, client):
        client.post("/students", json=BASE)
        r = client.post("/students", json=make(id=2, email="STUDENT@TEST.COM"))
        assert r.status_code == 400

    def test_update_own_email_allowed(self, seeded_client):
        """A student should be able to keep their own email on update."""
        payload = make(id=1, name="Asha Verma", age=21,
                       email="asha@test.com", gender="Female",
                       city="Mumbai", course="AI")
        r = seeded_client.put("/students/1", json=payload)
        assert r.status_code == 200

    def test_update_to_another_students_email_rejected(self, seeded_client):
        payload = make(id=1, name="Asha Verma", age=21,
                       email="ravi@test.com", gender="Female",
                       city="Mumbai", course="AI")
        r = seeded_client.put("/students/1", json=payload)
        assert r.status_code == 400


# ---------------------------------------------------------------------------
# Missing records (404)
# ---------------------------------------------------------------------------

class TestMissingRecords:
    def test_get_missing_student(self, client):
        r = client.get("/students/999")
        assert r.status_code == 404
        assert "not found" in r.json()["detail"].lower()

    def test_update_missing_student(self, client):
        r = client.put("/students/999", json=BASE)
        assert r.status_code == 404

    def test_delete_missing_student(self, client):
        r = client.delete("/students/999")
        assert r.status_code == 404


# ---------------------------------------------------------------------------
# Invalid data
# ---------------------------------------------------------------------------

class TestInvalidData:
    def test_age_too_young(self, client):
        r = client.post("/students", json=make(age=17))
        assert r.status_code == 422

    def test_age_boundary_18_allowed(self, client):
        r = client.post("/students", json=make(age=18))
        assert r.status_code == 201

    def test_invalid_email_format(self, client):
        r = client.post("/students", json=make(email="not-an-email"))
        assert r.status_code == 422

    def test_invalid_gender(self, client):
        r = client.post("/students", json=make(gender="Unknown"))
        assert r.status_code == 422

    def test_id_zero_rejected(self, client):
        r = client.post("/students", json=make(id=0))
        assert r.status_code == 422

    def test_id_negative_rejected(self, client):
        r = client.post("/students", json=make(id=-1))
        assert r.status_code == 422

    def test_contact_too_short(self, client):
        r = client.post("/students", json=make(contact="123"))
        assert r.status_code == 422

    def test_contact_too_long(self, client):
        r = client.post("/students", json=make(contact="1" * 16))
        assert r.status_code == 422

    def test_blank_name_rejected(self, client):
        r = client.post("/students", json=make(name="   "))
        assert r.status_code == 400
        assert "name" in r.json()["detail"].lower()

    def test_blank_course_rejected(self, client):
        r = client.post("/students", json=make(course="   "))
        assert r.status_code == 400
        assert "course" in r.json()["detail"].lower()

    def test_blank_city_rejected(self, client):
        r = client.post("/students", json=make(city="   "))
        assert r.status_code == 400
        assert "city" in r.json()["detail"].lower()

    def test_blank_contact_rejected(self, client):
        r = client.post("/students", json=make(contact="       "))
        assert r.status_code == 400
        assert "contact" in r.json()["detail"].lower()

    def test_search_blank_name_rejected(self, client):
        r = client.get("/students/search", params={"name": "  "})
        assert r.status_code == 400
