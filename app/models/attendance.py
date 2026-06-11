import enum
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.mixins import SoftDeleteMixin
 
 
class AttendanceStatus(str, enum.Enum):
    PRESENT = "присутствовал"
    ABSENT = "отсутствовал"
    EXCUSED = "уважительная причина"
    LATE = "опоздал"
 
 
class Attendance(Base, SoftDeleteMixin):
    __tablename__ = "attendance"
 
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False, index=True)
    teacher_username = Column(String(50), ForeignKey("users.username"), nullable=False)
    date = Column(Date, default=date.today, nullable=False, index=True)
    status = Column(SQLEnum(AttendanceStatus), default=AttendanceStatus.PRESENT, nullable=False)
    note = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
 
    student = relationship("Student", back_populates="attendance_records")
    subject = relationship("Subject", back_populates="attendance_records")