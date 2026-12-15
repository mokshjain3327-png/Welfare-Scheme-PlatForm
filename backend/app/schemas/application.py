from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ApplicationCreate(BaseModel):
    scheme_id: int


class ApplicationStatusUpdate(BaseModel):
    status: str
    remarks: Optional[str] = None


class ApplicationResponse(BaseModel):
    id: int
    scheme_id: int
    user_id: Optional[int] = None
    applicant_name: str
    applicant_email: str
    status: str
    remarks: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)