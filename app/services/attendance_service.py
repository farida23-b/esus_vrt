from datetime import date
from typing import List, Optional
from fastapi import HTTPException
from sqlalchemy.orm import Session
 
from app.models.attendance import Attendance
from app.models.student import Student
from app.schemas.attendance import AttendanceCreate, AttendanceUpdate
 
 
class AttendanceService:
 
    @staticmethod
    def _active(db: Session):
        return db.query(Attendance).filter(Attendance.is_deleted == False)
 
    @staticmethod
    def get_attendance_by_student_username(db: Session, username: str) -> List[Attendance]:
        from app.models.user import User
        user = db.query(User).filter(User.username == username, User.is_deleted == False).first()
        if not user:
            return []
        student = db.query(Student).filter(Student.email == user.email, Student.is_deleted == False).first()
        if not student:
            return []
        return AttendanceService._active(db).filter(Attendance.student_id == student.id).all()
 
    @staticmethod
    def get_attendance_by_group(
        db: Session, group_name: str,
        date_from: Optional[date] = None, date_to: Optional[date] = None
    ) -> List[Attendance]:
        students = db.query(Student).filter(
            Student.group_name == group_name, Student.is_deleted == False
        ).all()
        ids = [s.id for s in students]
        query = AttendanceService._active(db).filter(Attendance.student_id.in_(ids))
        if date_from:
            query = query.filter(Attendance.date >= date_from)
        if date_to:
            query = query.filter(Attendance.date <= date_to)
        return query.order_by(Attendance.date.desc()).all()
 
    @staticmethod
    def create_attendance(db: Session, data: AttendanceCreate, teacher_username: str) -> Attendance:
        if not db.query(Student).filter(Student.id == data.student_id, Student.is_deleted == False).first():
            raise HTTPException(status_code=404, detail=f"Студент {data.student_id} не найден")
        record = Attendance(**data.model_dump(), teacher_username=teacher_username)
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
 
    @staticmethod
    def update_attendance(db: Session, attendance_id: int, update_data: AttendanceUpdate) -> Attendance:
        record = AttendanceService._active(db).filter(Attendance.id == attendance_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Запись посещаемости не найдена")
        for key, value in update_data.model_dump(exclude_unset=True).items():
            setattr(record, key, value)
        db.commit()
        db.refresh(record)
        return record