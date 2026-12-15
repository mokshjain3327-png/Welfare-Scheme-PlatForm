
from getpass import getpass

from app.database import SessionLocal
from app.models.user import User
from app.auth import hash_password

db = SessionLocal()

try:
    name = input("Officer name: ").strip()
    email = input("Officer email: ").strip().lower()
    password = getpass("Officer password (minimum 8 characters): ")

    if not name or not email or len(password) < 8:
        raise ValueError("Invalid details or password too short")

    existing = db.query(User).filter(User.email == email).first()

    if existing:
        raise ValueError("This email already exists")

    officer = User(
        name=name,
        email=email,
        password_hash=hash_password(password),
        role="officer"
    )

    db.add(officer)
    db.commit()

    print("Officer account created successfully!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()
