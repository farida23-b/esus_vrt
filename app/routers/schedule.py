from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.user import User, UserRole
from app.schemas.schedule import ScheduleCreate, ScheduleResponse, ScheduleUpdate
from app.services.schedule_service import ScheduleService

router = APIRouter(prefix="/schedule", tags=["Schedule"])


@router.get("/me", response_model=List[ScheduleResponse])
async def get_my_schedule(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT, UserRole.TEACHER)),
):
    """
    Студент видит расписание своей группы.
    Преподаватель видит расписание своих занятий.
    """
    if current_user.role == UserRole.STUDENT:
        # Ищем студента по username через сервис
        return ScheduleService.get_schedule_by_student_username(db, current_user.username)
    else:
        return ScheduleService.get_schedule_by_teacher(db, current_user.username)


@router.get("/group/{group_name}", response_model=List[ScheduleResponse])
async def get_schedule_by_group(
    group_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF, UserRole.MINISTRY)
    ),
):
    """Деканат и министерство смотрят расписание любой группы"""
    return ScheduleService.get_schedule_by_group(db, group_name)


@router.post("/", response_model=ScheduleResponse, status_code=status.HTTP_201_CREATED)
async def create_schedule(
    schedule_data: ScheduleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    """Деканат создаёт запись расписания"""
    return ScheduleService.create_schedule(db, schedule_data)


@router.put("/{schedule_id}", response_model=ScheduleResponse)
async def update_schedule(
    schedule_id: int,
    update_data: ScheduleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    """Деканат редактирует расписание"""
    return ScheduleService.update_schedule(db, schedule_id, update_data)


@router.delete("/{schedule_id}")
async def delete_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    ScheduleService.delete_schedule(db, schedule_id)
    return {"message": f"Запись расписания {schedule_id} удалена"}