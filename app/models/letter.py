# app/models/letter.py
import enum
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class LetterPriority(enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"

class Letter(Base):
    __tablename__ = "letters"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    sender_id = Column(Integer, ForeignKey("staff.id"), nullable=False)
    receiver_department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    attachment = Column(String(512), nullable=True)  # stored filename (path relative to uploads/)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    priority = Column(Enum(LetterPriority), default=LetterPriority.medium, nullable=False)

    # relationships (string names to avoid circular import issues)
    sender = relationship("Staff", back_populates="letters_sent")
    receiver_department = relationship("Department", back_populates="letters_received")
