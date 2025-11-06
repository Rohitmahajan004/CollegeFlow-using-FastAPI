# app/schemas/staff_schema.py
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import date, datetime

class StaffCreate(BaseModel):
    user_id: int = Field(..., description="User ID linked to this staff")
    department_id: int
    designation: str = Field(..., min_length=2, max_length=100)
    joined_on: date

class StaffUpdate(BaseModel):
    department_id: Optional[int] = None
    designation: Optional[str] = None
    is_active: Optional[bool] = None

class StaffOut(BaseModel):
    id: int
    user_id: int
    department_id: int
    designation: str
    joined_on: date
    is_active: bool

    model_config = {"from_attributes": True}
