# app/models/department.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    head_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Use string names for cross-file models
    head = relationship("User", backref="headed_departments", foreign_keys=[head_id])
    staff_members = relationship("Staff", back_populates="department", cascade="all, delete-orphan")
    students = relationship("Student", back_populates="department", cascade="all, delete-orphan")
    letters_received = relationship("Letter", back_populates="receiver_department")
    announcements = relationship("Announcement", back_populates="department")
