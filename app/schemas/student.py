"""
Pydantic схемы для валидации данных
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime
from app.models.student import StudentStatus

class StudentCreate(BaseModel):
    """Схема для создания нового студента"""
    first_name: str = Field(..., min_length=2, max_length=50, description="Имя")
    last_name: str = Field(..., min_length=2, max_length=50, description="Фамилия")
    middle_name: Optional[str] = Field(None, max_length=50, description="Отчество")
    birth_date: date = Field(..., description="Дата рождения")
    passport_number: str = Field(..., pattern=r'^[A-Z0-9]{9}$', description="Номер паспорта")
    phone: str = Field(..., pattern=r'^\+992[0-9]{9}$', description="Телефон (+992XXXXXXXXX)")
    email: str = Field(..., description="Email")
    university_name: str = Field(..., description="Название вуза")
    faculty_name: str = Field(..., description="Название факультета")
    group_name: str = Field(..., description="Название группы")
    enrollment_year: int = Field(..., ge=2020, le=2026, description="Год поступления")

class StudentResponse(StudentCreate):
    """Схема для ответа с данными студента"""
    id: int
    student_id: str  # Номер зачетки
    status: StudentStatus
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class StudentUpdate(BaseModel):
    """Схема для частичного обновления данных студента"""
    first_name: Optional[str] = Field(None, min_length=2, max_length=50)
    last_name: Optional[str] = Field(None, min_length=2, max_length=50)
    middle_name: Optional[str] = None
    phone: Optional[str] = Field(None, pattern=r'^\+992[0-9]{9}$')
    email: Optional[str] = None
    group_name: Optional[str] = None
    status: Optional[StudentStatus] = None