from typing import Optional
from pydantic import BaseModel, Field


class EligibilityRequest(BaseModel):
    age: Optional[int] = Field(default=None, ge=0, le=120)
    state: Optional[str] = None
    annual_income: Optional[float] = Field(default=None, ge=0)
    occupation: Optional[str] = None
    gender: Optional[str] = None
    category: Optional[str] = None