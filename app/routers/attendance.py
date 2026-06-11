from typing import List, Optional
from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_active_user, require_roles
from app.models.user import User, UserRole
from app.schemas.attendance import AttendanceCreate, AttendanceResponse, AttendanceUpdate
from app.services.attendance_service import AttendanceService

router = APIRouter(prefix="/attendance", tags=["Attendance"])


@router.get("/me", response_model=List[AttendanceResponse])
async def get_my_attendance(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT)),
):
    """Студент смотрит свою посещаемость"""
    return AttendanceService.get_attendance_by_student_username(db, current_user.username)


@router.get("/group/{group_name}", response_model=List[AttendanceResponse])
async def get_attendance_by_group(
    group_name: str,
    date_from: Optional[date] = Query(None, description="С какой даты"),
    date_to: Optional[date] = Query(None, description="По какую дату"),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF, UserRole.TEACHER, UserRole.MINISTRY)
    ),
):
    """Деканат / преподаватель смотрят посещаемость группы"""
    return AttendanceService.get_attendance_by_group(db, group_name, date_from, date_to)


@router.post("/", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
async def mark_attendance(
    attendance_data: AttendanceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.TEACHER, UserRole.UNIVERSITY_STAFF, UserRole.ADMIN)),
):
    """Преподаватель ставит отметку о посещаемости"""
    return AttendanceService.create_attendance(db, attendance_data, teacher_username=current_user.username)


@router.put("/{attendance_id}", response_model=AttendanceResponse)
async def update_attendance(
    attendance_id: int,
    update_data: AttendanceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.TEACHER, UserRole.UNIVERSITY_STAFF, UserRole.ADMIN)),
):
    """Исправить статус посещаемости"""
    return AttendanceService.update_attendance(db, attendance_id, update_data)