from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status
 
from app.schemas.student import StudentCreate, StudentUpdate
from app.models.student import Student, StudentStatus
 
 
class StudentService:
 
    @staticmethod
    def _active(db: Session):
        """Базовый запрос — только не удалённые студенты"""
        return db.query(Student).filter(Student.is_deleted == False)
 
    @staticmethod
    def get_all_students(
        db: Session,
        limit: int = 10,
        offset: int = 0,
        university: Optional[str] = None,
        status_filter: Optional[StudentStatus] = None,
    ) -> List[Student]:
        query = StudentService._active(db)
        if university:
            query = query.filter(func.lower(Student.university_name) == func.lower(university))
        if status_filter:
            query = query.filter(Student.status == status_filter)
        return query.offset(offset).limit(limit).all()
 
    @staticmethod
    def get_student_by_id(db: Session, student_id: int) -> Student:
        student = StudentService._active(db).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Студент с ID {student_id} не найден",
            )
        return student
 
    @staticmethod
    def get_students_by_university(
        db: Session, university_name: str, limit: int = 10, offset: int = 0
    ) -> Tuple[List[Student], int]:
        query = StudentService._active(db).filter(
            func.lower(Student.university_name) == func.lower(university_name)
        )
        total = query.count()
        if total == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Студенты в вузе '{university_name}' не найдены",
            )
        return query.offset(offset).limit(limit).all(), total
 
    @staticmethod
    def create_student(db: Session, student_data: StudentCreate) -> Student:
        # Паспорт уникален среди активных записей
        existing = db.query(Student).filter(
            Student.passport_number == student_data.passport_number,
            Student.is_deleted == False,
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Студент с паспортом {student_data.passport_number} уже существует",
            )
        last = db.query(Student).order_by(Student.id.desc()).first()
        next_id = (last.id + 1) if last else 1
        student_id_number = f"{student_data.enrollment_year}-{next_id:04d}"
 
        db_student = Student(
            student_id=student_id_number,
            status=StudentStatus.STUDYING,
            **student_data.model_dump(),
        )
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        return db_student
 
    @staticmethod
    def update_student(db: Session, student_id: int, update_data: StudentUpdate) -> Student:
        db_student = StudentService.get_student_by_id(db, student_id)
        for key, value in update_data.model_dump(exclude_unset=True).items():
            setattr(db_student, key, value)
        db.commit()
        db.refresh(db_student)
        return db_student
 
    @staticmethod
    def delete_student(db: Session, student_id: int) -> Student:
        """Мягкое удаление — данные остаются в БД"""
        db_student = StudentService.get_student_by_id(db, student_id)
        db_student.soft_delete()
        db.commit()
        return db_student
 
    @staticmethod
    def restore_student(db: Session, student_id: int) -> Student:
        """Восстановить мягко удалённого студента"""
        student = db.query(Student).filter(
            Student.id == student_id,
            Student.is_deleted == True,
        ).first()
        if not student:
            raise HTTPException(status_code=404, detail="Удалённый студент не найден")
        student.restore()
        db.commit()
        db.refresh(student)
        return student
 
    @staticmethod
    def get_deleted_students(db: Session) -> List[Student]:
        """Список мягко удалённых студентов (для администратора)"""
        return db.query(Student).filter(Student.is_deleted == True).all()
 
    @staticmethod
    def get_statistics(db: Session) -> Dict[str, Any]:
        total = StudentService._active(db).count()
        uni_stats = (
            StudentService._active(db)
            .with_entities(Student.university_name, func.count(Student.id))
            .group_by(Student.university_name)
            .all()
        )
        status_stats = (
            StudentService._active(db)
            .with_entities(Student.status, func.count(Student.id))
            .group_by(Student.status)
            .all()
        )
        year_stats = (
            StudentService._active(db)
            .with_entities(Student.enrollment_year, func.count(Student.id))
            .group_by(Student.enrollment_year)
            .all()
        )
        return {
            "total_students": total,
            "universities": {uni: cnt for uni, cnt in uni_stats},
            "statuses": {s.value: cnt for s, cnt in status_stats},
            "by_year": {year: cnt for year, cnt in year_stats},
        }
 
    @staticmethod
    def search_by_name(
        db: Session, first_name: Optional[str] = None, last_name: Optional[str] = None
    ) -> List[Student]:
        query = StudentService._active(db)
        if first_name:
            query = query.filter(Student.first_name.ilike(f"%{first_name}%"))
        if last_name:
            query = query.filter(Student.last_name.ilike(f"%{last_name}%"))
        return query.all()
 
    @staticmethod
    def get_by_passport(db: Session, passport_number: str) -> Student:
        student = StudentService._active(db).filter(
            Student.passport_number == passport_number
        ).first()
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Студент с паспортом {passport_number} не найден",
            )
        return student