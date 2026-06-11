from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.user import User, UserRole
from app.schemas.subject import SubjectCreate, SubjectResponse, SubjectUpdate
from app.services.subject_service import SubjectService

router = APIRouter(prefix="/subjects", tags=["Subjects"])

# Роли, которым разрешено создавать/редактировать/удалять дисциплины
_MANAGE_ROLES = (UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)


@router.get("/", response_model=List[SubjectResponse])
async def get_subjects(
    university_name: Optional[str] = Query(None, description="Фильтр по вузу"),
    group_name: Optional[str] = Query(None, description="Фильтр по группе"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*_MANAGE_ROLES, UserRole.TEACHER)),
):
    """Список дисциплин. Доступно: admin, staff, teacher"""
    return SubjectService.get_all(db, university_name, group_name, limit, offset)


@router.get("/{subject_id}", response_model=SubjectResponse)
async def get_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*_MANAGE_ROLES, UserRole.TEACHER)),
):
    """Получить дисциплину по ID"""
    return SubjectService.get_by_id(db, subject_id)


@router.post("/", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED)
async def create_subject(
    data: SubjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*_MANAGE_ROLES)),
):
    """
    Создать дисциплину.
    Доступно: admin, staff (сотрудник вуза / деканат)
    """
    return SubjectService.create(db, data)


@router.put("/{subject_id}", response_model=SubjectResponse)
async def update_subject(
    subject_id: int,
    data: SubjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*_MANAGE_ROLES)),
):
    """
    Обновить данные дисциплины.
    Доступно: admin, staff
    """
    return SubjectService.update(db, subject_id, data)


@router.delete("/{subject_id}", response_model=SubjectResponse)
async def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*_MANAGE_ROLES)),
):
    """
    Мягкое удаление дисциплины (is_deleted=True).
    Связанные оценки и посещаемость сохраняются.
    Доступно: admin, staff
    """
    return SubjectService.soft_delete(db, subject_id)


@router.post("/{subject_id}/restore", response_model=SubjectResponse)
async def restore_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """
    Восстановить удалённую дисциплину.
    Доступно: только admin
    """
    return SubjectService.restore(db, subject_id)