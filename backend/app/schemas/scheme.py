from pydantic import BaseModel, ConfigDict
from typing import Optional


class SchemeCreate(BaseModel):
    name: str
    description: str
    category: str
    level: str
    state: Optional[str] = None
    benefits: Optional[str] = None
    eligibility: dict
    documents: list
    official_url: str
    source_name: str


class SchemeResponse(SchemeCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)