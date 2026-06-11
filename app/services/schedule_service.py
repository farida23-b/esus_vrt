from typing import List
from fastapi import HTTPException
from sqlalchemy.orm import Session
 
from app.models.schedule import Schedule
from app.models.student import Student
from app.schemas.schedule import ScheduleCreate, ScheduleUpdate
 
 
class ScheduleService:
 
    @staticmethod
    def _active(db: Session):
        return db.query(Schedule).filter(Schedule.is_deleted == False)
 
    @staticmethod
    def get_schedule_by_student_username(db: Session, username: str) -> List[Schedule]:
        from app.models.user import User
        user = db.query(User).filter(User.username == username, User.is_deleted == False).first()
        if not user:
            return []
        student = db.query(Student).filter(Student.email == user.email, Student.is_deleted == False).first()
        if not student:
            return []
        return ScheduleService._active(db).filter(Schedule.group_name == student.group_name).all()
 
    @staticmethod
    def get_schedule_by_teacher(db: Session, teacher_username: str) -> List[Schedule]:
        return ScheduleService._active(db).filter(Schedule.teacher_username == teacher_username).all()
 
    @staticmethod
    def get_schedule_by_group(db: Session, group_name: str) -> List[Schedule]:
        return ScheduleService._active(db).filter(Schedule.group_name == group_name).all()
 
    @staticmethod
    def create_schedule(db: Session, data: ScheduleCreate) -> Schedule:
        record = Schedule(**data.model_dump())
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
 
    @staticmethod
    def update_schedule(db: Session, schedule_id: int, update_data: ScheduleUpdate) -> Schedule:
        record = ScheduleService._active(db).filter(Schedule.id == schedule_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Запись расписания не найдена")
        for key, value in update_data.model_dump(exclude_unset=True).items():
            setattr(record, key, value)
        db.commit()
        db.refresh(record)
        return record
 
    @staticmethod
    def delete_schedule(db: Session, schedule_id: int) -> None:
        record = ScheduleService._active(db).filter(Schedule.id == schedule_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Запись расписания не найдена")
        record.soft_delete()
        db.commit()