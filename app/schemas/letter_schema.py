# app/schemas/letter_schema.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class LetterCreate(BaseModel):
    # Note: for file upload endpoint we accept form fields; this schema is useful
    title: str = Field(..., min_length=2, max_length=200)
    content: str = Field(..., min_length=1)
    receiver_department_id: int
    priority: Optional[str] = Field("medium", description="low, medium, high")

class LetterOut(BaseModel):
    id: int
    title: str
    content: str
    sender_id: int
    receiver_department_id: int
    attachment: Optional[str] = None   # attachment filename or URL
    priority: str
    created_at: datetime

    model_config = {"from_attributes": True}
