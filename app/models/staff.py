# app/models/staff.py
from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    designation = Column(String(100), nullable=False)
    joined_on = Column(Date, nullable=False)
    is_active = Column(Boolean, default=True)

    # Use string references for related models
    user = relationship("User", backref="staff_profile")
    department = relationship("Department", back_populates="staff_members")
    letters_sent = relationship("Letter", back_populates="sender")
    tasks_assigned = relationship("Task", back_populates="assigned_by_staff")
    announcements_created = relationship("Announcement", back_populates="created_by_staff")
