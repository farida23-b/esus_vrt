from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from app.models.attendance import AttendanceStatus
 
class AttendanceCreate(BaseModel):
    student_id: int
    subject_id: int
    date: date
    status: AttendanceStatus = AttendanceStatus.PRESENT
    note: Optional[str] = None
 
class AttendanceUpdate(BaseModel):
    status: Optional[AttendanceStatus] = None
    note: Optional[str] = None
 
class AttendanceResponse(AttendanceCreate):
    id: int
    teacher_username: str
    created_at: datetime
    class Config:
        from_attributes = True