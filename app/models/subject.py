from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.core.database import Base


class Subject(Base):
    """Учебная дисциплина"""
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    teacher_username = Column(String(50), ForeignKey("users.username"), nullable=True)
    group_name = Column(String(50), nullable=False)
    university_name = Column(String(150), nullable=False)

    # Soft delete
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    # Audit
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships — без cascade, потому что используем soft delete
    grades = relationship("Grade", back_populates="subject")
    attendance_records = relationship("Attendance", back_populates="subject")
    schedule_slots = relationship("Schedule", back_populates="subject")