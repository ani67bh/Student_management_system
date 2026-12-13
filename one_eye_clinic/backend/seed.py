"""Run once after first startup to create initial staff and doctor accounts."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import Base, SessionLocal, engine
from models.user import User
from models.doctor import Doctor
from models.staff import Staff
from services.auth_service import hash_password

Base.metadata.create_all(bind=engine)


def seed():
    db = SessionLocal()
    try:
        if not db.query(User).filter_by(email="staff@clinic.com").first():
            user = User(email="staff@clinic.com", password_hash=hash_password("staffpass123"), role="staff")
            db.add(user)
            db.flush()
            db.add(Staff(user_id=user.id, full_name="Clinic Staff"))
            print("Created staff account: staff@clinic.com / staffpass123")

        if not db.query(User).filter_by(email="doctor@clinic.com").first():
            user = User(email="doctor@clinic.com", password_hash=hash_password("doctorpass123"), role="doctor")
            db.add(user)
            db.flush()
            db.add(Doctor(user_id=user.id, full_name="Dr. Rajan Kumar", specialization="Ophthalmologist"))
            print("Created doctor account: doctor@clinic.com / doctorpass123")

        db.commit()
        print("Seeding complete.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
