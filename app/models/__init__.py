# app/models/__init__.py
from app.models.user import User
from app.models.department import Department
from app.models.staff import Staff
from app.models.student import Student
from app.models.letter import Letter
from app.models.task import Task
from app.models.announcement import Announcement

__all__ = [
    "User",
    "Department",
    "Staff",
    "Student",
    "Letter",
    "Task",
    "Announcement",
]
