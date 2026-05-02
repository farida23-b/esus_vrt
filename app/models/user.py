import enum
from sqlalchemy import Column, Integer, String, Enum as SQLEnum, Boolean
from app.core.database import Base

class UserRole(str, enum.Enum):
    ADMIN = "admin"           # Администратор системы
    UNIVERSITY_STAFF = "staff" # Сотрудник ВУЗа
    STUDENT = "student"       # Студент
    TEACHER = "teacher"       # Преподаватель

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.STUDENT, nullable=False)
    is_active = Column(Boolean, default=True)
