
from pydantic import BaseModel, ConfigDict
from typing import Optional


class ApplicationCreate(BaseModel):
    scheme_id: int
    applicant_name: str
    applicant_email: str


class ApplicationStatusUpdate(BaseModel):
    status: str
    remarks: Optional[str] = None


class ApplicationResponse(BaseModel):
    id: int
    scheme_id: int
    applicant_name: str
    applicant_email: str
    status: str
    remarks: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
