from pydantic import BaseModel
from typing import Optional
from datetime import time
from app.models.schedule import WeekDay
 
class ScheduleCreate(BaseModel):
    subject_id: int
    group_name: str
    teacher_username: Optional[str] = None
    weekday: WeekDay
    start_time: time
    end_time: time
    room: Optional[str] = None
    university_name: str
 
class ScheduleUpdate(BaseModel):
    weekday: Optional[WeekDay] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    room: Optional[str] = None
    teacher_username: Optional[str] = None
 
class ScheduleResponse(ScheduleCreate):
    id: int
    class Config:
        from_attributes = True