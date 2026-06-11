import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.mixins import SoftDeleteMixin
 
 
class GradeType(str, enum.Enum):
    CURRENT = "текущий"
    MIDTERM = "рубежный"
    FINAL = "итоговый"
 
 
class Grade(Base, SoftDeleteMixin):
    __tablename__ = "grades"
 
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False, index=True)
    teacher_username = Column(String(50), ForeignKey("users.username"), nullable=False)
    grade = Column(Float, nullable=False)
    grade_type = Column(SQLEnum(GradeType), default=GradeType.CURRENT, nullable=False)
    comment = Column(String(300), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
 
    student = relationship("Student", back_populates="grades")
    subject = relationship("Subject", back_populates="grades")