from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DocumentReview(BaseModel):
    status: str
    remarks: Optional[str] = None


class DocumentResponse(BaseModel):
    id: int
    application_id: int
    document_name: str
    status: str
    remarks: Optional[str] = None
    submitted_at: Optional[datetime] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)