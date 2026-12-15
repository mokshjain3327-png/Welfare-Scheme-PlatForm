from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.sql import func
from app.database import Base


class Scheme(Base):
    __tablename__ = "schemes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)
    level = Column(String(50), nullable=False)
    state = Column(String(100), nullable=True)
    benefits = Column(Text, nullable=True)
    eligibility = Column(JSON, nullable=False)
    documents = Column(JSON, nullable=False)
    official_url = Column(String(500), nullable=False)
    source_name = Column(String(150), nullable=False)
    last_verified = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())