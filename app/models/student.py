# app/models/student.py
from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    roll_no = Column(String(50), unique=True, nullable=False)
    year = Column(Integer, nullable=False)
    section = Column(String(10), nullable=False)
    joined_on = Column(Date, nullable=False)

    user = relationship("User", backref="student_profile")
    department = relationship("Department", back_populates="students")
    tasks = relationship("Task", back_populates="assigned_to_student")
