
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database import Base


class ApplicationStatusHistory(Base):
    __tablename__ = "application_status_history"

    id = Column(Integer, primary_key=True, index=True)

    application_id = Column(
        Integer,
        ForeignKey("applications.id"),
        nullable=False
    )

    status = Column(String(50), nullable=False)
    remarks = Column(Text, nullable=True)

    changed_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
