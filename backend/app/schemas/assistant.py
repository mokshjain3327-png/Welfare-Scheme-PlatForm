from typing import Optional
from pydantic import BaseModel, Field


class AssistantRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    language: Optional[str] = "auto"