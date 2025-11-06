# app/models/task.py
from sqlalchemy import Column, Integer, String, Text, Date, Enum, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class TaskStatus(enum.Enum):
    pending = "pending"
    completed = "completed"
    cancelled = "cancelled"

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    assigned_by = Column(Integer, ForeignKey("staff.id"), nullable=False)
    assigned_to = Column(Integer, ForeignKey("students.id"), nullable=False)
    due_date = Column(Date, nullable=False)
    status = Column(Enum(TaskStatus), default=TaskStatus.pending)
    file_upload = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    assigned_by_staff = relationship("Staff", back_populates="tasks_assigned")
    assigned_to_student = relationship("Student", back_populates="tasks")
