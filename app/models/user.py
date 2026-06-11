import enum
from sqlalchemy import Column, Integer, String, Enum as SQLEnum, Boolean
from app.core.database import Base
from app.models.mixins import SoftDeleteMixin


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    UNIVERSITY_STAFF = "staff"
    TEACHER = "teacher"
    STUDENT = "student"
    MINISTRY = "ministry"


class User(Base, SoftDeleteMixin):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.STUDENT, nullable=False)
    is_active = Column(Boolean, default=True)
    # is_deleted, deleted_at — наследуются из SoftDeleteMixin