from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.student import Student, StudentStatus
from app.models.grade import Grade
from app.models.attendance import Attendance, AttendanceStatus


class AnalyticsService:

    @staticmethod
    def get_summary(db: Session) -> Dict[str, Any]:
        total_students = db.query(Student).count()

        # Средний балл по всей системе
        avg_grade_row = db.query(func.avg(Grade.grade)).scalar()
        avg_grade = round(float(avg_grade_row), 2) if avg_grade_row else None

        # % посещаемости (присутствовал / всего записей)
        total_att = db.query(Attendance).count()
        present_att = db.query(Attendance).filter(
            Attendance.status == AttendanceStatus.PRESENT
        ).count()
        attendance_pct = round(present_att / total_att * 100, 1) if total_att else None

        status_stats = (
            db.query(Student.status, func.count(Student.id))
            .group_by(Student.status)
            .all()
        )

        return {
            "total_students": total_students,
            "average_grade": avg_grade,
            "attendance_percent": attendance_pct,
            "by_status": {s.value: cnt for s, cnt in status_stats},
        }

    @staticmethod
    def get_by_university(db: Session) -> List[Dict[str, Any]]:
        rows = (
            db.query(Student.university_name, func.count(Student.id))
            .group_by(Student.university_name)
            .all()
        )
        return [{"university": name, "student_count": cnt} for name, cnt in rows]

    @staticmethod
    def get_enrollment_trend(db: Session) -> List[Dict[str, Any]]:
        rows = (
            db.query(Student.enrollment_year, func.count(Student.id))
            .group_by(Student.enrollment_year)
            .order_by(Student.enrollment_year)
            .all()
        )
        return [{"year": year, "enrolled": cnt} for year, cnt in rows]

    @staticmethod
    def get_students_for_export(
        db: Session, university: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        query = db.query(Student)
        if university:
            query = query.filter(
                func.lower(Student.university_name) == func.lower(university)
            )
        students = query.order_by(Student.last_name, Student.first_name).all()
        return [
            {
                "id": s.id,
                "student_id": s.student_id,
                "last_name": s.last_name,
                "first_name": s.first_name,
                "middle_name": s.middle_name or "",
                "university_name": s.university_name,
                "faculty_name": s.faculty_name,
                "group_name": s.group_name,
                "enrollment_year": s.enrollment_year,
                "status": s.status.value,
                "email": s.email,
                "phone": s.phone,
            }
            for s in students
        ]