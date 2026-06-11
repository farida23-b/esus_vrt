import enum
from sqlalchemy import Column, Integer, String, Time, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.mixins import SoftDeleteMixin
 
 
class WeekDay(str, enum.Enum):
    MONDAY = "Понедельник"
    TUESDAY = "Вторник"
    WEDNESDAY = "Среда"
    THURSDAY = "Четверг"
    FRIDAY = "Пятница"
    SATURDAY = "Суббота"
 
 
class Schedule(Base, SoftDeleteMixin):
    __tablename__ = "schedule"
 
    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False, index=True)
    group_name = Column(String(50), nullable=False, index=True)
    teacher_username = Column(String(50), ForeignKey("users.username"), nullable=True)
    weekday = Column(SQLEnum(WeekDay), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    room = Column(String(50), nullable=True)
    university_name = Column(String(150), nullable=False)
 
    subject = relationship("Subject", back_populates="schedule_slots")