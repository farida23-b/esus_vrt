from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class SubjectCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=150, description="Название дисциплины")
    teacher_username: Optional[str] = Field(None, max_length=50, description="Username преподавателя")
    group_name: str = Field(..., min_length=1, max_length=50, description="Название группы")
    university_name: str = Field(..., min_length=2, max_length=150, description="Название вуза")


class SubjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=150)
    teacher_username: Optional[str] = Field(None, max_length=50)
    group_name: Optional[str] = Field(None, min_length=1, max_length=50)
    university_name: Optional[str] = Field(None, min_length=2, max_length=150)


class SubjectResponse(BaseModel):
    id: int
    name: str
    teacher_username: Optional[str]
    group_name: str
    university_name: str
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True