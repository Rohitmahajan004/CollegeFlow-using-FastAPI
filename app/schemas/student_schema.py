# app/schemas/student_schema.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date

class StudentCreate(BaseModel):
    user_id: int
    department_id: int
    roll_no: str = Field(..., min_length=2, max_length=50)
    year: int
    section: str = Field(..., max_length=10)
    joined_on: date

class StudentUpdate(BaseModel):
    department_id: Optional[int] = None
    year: Optional[int] = None
    section: Optional[str] = None

class StudentOut(BaseModel):
    id: int
    user_id: int
    department_id: int
    roll_no: str
    year: int
    section: str
    joined_on: date

    model_config = {"from_attributes": True}
