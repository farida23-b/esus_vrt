from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
 
from app.models.grade import Grade
from app.models.student import Student
from app.schemas.grade import GradeCreate
 
 
class GradeService:
 
    @staticmethod
    def _active(db: Session):
        return db.query(Grade).filter(Grade.is_deleted == False)
 
    @staticmethod
    def get_grades_by_student_username(db: Session, username: str) -> List[Grade]:
        from app.models.user import User
        user = db.query(User).filter(User.username == username, User.is_deleted == False).first()
        if not user:
            return []
        student = db.query(Student).filter(Student.email == user.email, Student.is_deleted == False).first()
        if not student:
            return []
        return GradeService._active(db).filter(Grade.student_id == student.id).all()
 
    @staticmethod
    def get_grades_by_group(db: Session, group_name: str, subject_id: Optional[int] = None) -> List[Grade]:
        students = db.query(Student).filter(
            Student.group_name == group_name, Student.is_deleted == False
        ).all()
        ids = [s.id for s in students]
        query = GradeService._active(db).filter(Grade.student_id.in_(ids))
        if subject_id:
            query = query.filter(Grade.subject_id == subject_id)
        return query.all()
 
    @staticmethod
    def create_grade(db: Session, grade_data: GradeCreate, teacher_username: str) -> Grade:
        if not db.query(Student).filter(Student.id == grade_data.student_id, Student.is_deleted == False).first():
            raise HTTPException(status_code=404, detail=f"Студент {grade_data.student_id} не найден")
        db_grade = Grade(**grade_data.model_dump(), teacher_username=teacher_username)
        db.add(db_grade)
        db.commit()
        db.refresh(db_grade)
        return db_grade
 
    @staticmethod
    def delete_grade(db: Session, grade_id: int) -> None:
        grade = GradeService._active(db).filter(Grade.id == grade_id).first()
        if not grade:
            raise HTTPException(status_code=404, detail="Оценка не найдена")
        grade.soft_delete()
        db.commit()