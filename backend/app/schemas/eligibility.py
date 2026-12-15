
from pydantic import BaseModel
from typing import Optional


class EligibilityRequest(BaseModel):
    age: Optional[int] = None
    state: Optional[str] = None
    annual_income: Optional[float] = None
    occupation: Optional[str] = None
    gender: Optional[str] = None
    category: Optional[str] = None
