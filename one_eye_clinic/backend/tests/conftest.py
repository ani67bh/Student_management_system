"""Shared fixtures: in-memory SQLite test DB and seeded test client."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
from models.user import User
from models.doctor import Doctor
from models.staff import Staff
from services.auth_service import hash_password

# StaticPool keeps a single connection open — required for in-memory SQLite
# so that fixtures and test requests share the same database.
TEST_DB_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def reset_db():
    """Drop and recreate all tables before each test for isolation."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def seeded_db(db):
    """Seed one staff, one doctor, one patient user into the test DB."""
    staff_user = User(email="staff@test.com", password_hash=hash_password("staffpass123"), role="staff")
    db.add(staff_user)
    db.flush()
    db.add(Staff(user_id=staff_user.id, full_name="Test Staff"))

    doc_user = User(email="doctor@test.com", password_hash=hash_password("doctorpass123"), role="doctor")
    db.add(doc_user)
    db.flush()
    db.add(Doctor(user_id=doc_user.id, full_name="Dr. Test", specialization="Ophthalmologist"))

    db.commit()
    return {"staff_email": "staff@test.com", "doctor_email": "doctor@test.com"}


def login(client, email, password):
    """Helper: log in and return the JWT token."""
    r = client.post("/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, f"Login failed: {r.json()}"
    return r.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}
