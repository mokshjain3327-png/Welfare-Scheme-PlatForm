from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.sql import func

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="citizen", nullable=False)

    age = Column(Integer, nullable=True)
    gender = Column(String(30), nullable=True)
    state = Column(String(100), nullable=True)
    district = Column(String(100), nullable=True)
    annual_income = Column(Float, nullable=True)
    occupation = Column(String(100), nullable=True)
    category = Column(String(50), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())