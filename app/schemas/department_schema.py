# app/schemas/department_schema.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# ---- Request Schemas ----
class DepartmentCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    head_id: Optional[int] = None

class DepartmentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    head_id: Optional[int] = None

# ---- Response Schema ----
class DepartmentOut(BaseModel):
    id: int
    name: str
    head_id: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}
