import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Date, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.mixins import SoftDeleteMixin


class StudentStatus(str, enum.Enum):
    STUDYING = "действующий"
    ACADEMIC_LEAVE = "академический отпуск"
    GRADUATED = "выпустился"
    EXPELLED = "отчислен"


class Student(Base, SoftDeleteMixin):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(20), unique=True, index=True)
    first_name = Column(String(50), index=True, nullable=False)
    last_name = Column(String(50), index=True, nullable=False)
    middle_name = Column(String(50), nullable=True)
    birth_date = Column(Date, nullable=False)
    passport_number = Column(String(20), unique=True, index=True, nullable=False)
    phone = Column(String(20), nullable=False)
    email = Column(String(100), index=True, nullable=False)
    university_name = Column(String(150), index=True, nullable=False)
    faculty_name = Column(String(150), nullable=False)
    group_name = Column(String(50), nullable=False)
    enrollment_year = Column(Integer, nullable=False)
    status = Column(SQLEnum(StudentStatus), default=StudentStatus.STUDYING, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    # is_deleted, deleted_at — из SoftDeleteMixin

    # cascade убран — связанные записи живут самостоятельно
    grades = relationship("Grade", back_populates="student")
    attendance_records = relationship("Attendance", back_populates="student")
    document_requests = relationship("DocumentRequest", back_populates="student")