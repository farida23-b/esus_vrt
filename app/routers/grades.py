from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_active_user, require_roles
from app.models.user import User, UserRole
from app.schemas.grade import GradeCreate, GradeResponse
from app.services.grade_service import GradeService

router = APIRouter(prefix="/grades", tags=["Grades"])


@router.get("/me", response_model=List[GradeResponse])
async def get_my_grades(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT)),
):
    """Студент смотрит свои оценки"""
    return GradeService.get_grades_by_student_username(db, current_user.username)


@router.get("/group/{group_name}", response_model=List[GradeResponse])
async def get_grades_by_group(
    group_name: str,
    subject_id: Optional[int] = Query(None, description="Фильтр по дисциплине"),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF, UserRole.TEACHER, UserRole.MINISTRY)
    ),
):
    """Деканат / преподаватель / министерство смотрят оценки группы"""
    return GradeService.get_grades_by_group(db, group_name, subject_id)


@router.post("/", response_model=GradeResponse, status_code=status.HTTP_201_CREATED)
async def create_grade(
    grade_data: GradeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.TEACHER, UserRole.UNIVERSITY_STAFF, UserRole.ADMIN)),
):
    """Преподаватель выставляет оценку"""
    return GradeService.create_grade(db, grade_data, teacher_username=current_user.username)


@router.delete("/{grade_id}", status_code=status.HTTP_200_OK)
async def delete_grade(
    grade_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    GradeService.delete_grade(db, grade_id)
    return {"message": f"Оценка {grade_id} удалена"}