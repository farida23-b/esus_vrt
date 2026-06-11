from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.grade import GradeType
 
class GradeCreate(BaseModel):
    student_id: int
    subject_id: int
    grade: float = Field(..., ge=0, le=10, description="Оценка от 0 до 10")
    grade_type: GradeType = GradeType.CURRENT
    comment: Optional[str] = Field(None, max_length=300)
 
class GradeResponse(GradeCreate):
    id: int
    teacher_username: str
    created_at: datetime
    class Config:
        from_attributes = True