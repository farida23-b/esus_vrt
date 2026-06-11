from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import List
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_active_user, require_roles
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.user_service import UserService
from app.core.database import get_db

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=List[UserResponse])
async def get_all_users(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    return UserService.get_all_users(db, limit=limit, offset=offset)


# ВАЖНО: /exists/{username} должен быть ВЫШЕ /{user_id},
# иначе FastAPI будет пытаться привести "exists" к int и падать с 422
@router.get("/exists/{username}")
async def check_user_exists(
    username: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    user = UserService.get_user_by_username(db, username)
    return {"username": username, "exists": bool(user)}


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    user = UserService.get_user_by_id(db, user_id)
    # Пользователь может смотреть только себя; админ — любого
    if current_user.id != user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для просмотра информации о пользователе",
        )
    return user


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),  # только админ создаёт с любой ролью
):
    return UserService.create_user(db, user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для изменения пользователя",
        )
    return UserService.update_user(db, user_id, user_update)


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    deleted_user = UserService.delete_user(db, user_id)
    return {
        "message": f"Пользователь {deleted_user.username} успешно удалён",
        "deleted_id": user_id,
    }

@router.post("/{user_id}/restore", response_model=UserResponse)
async def restore_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Восстановить мягко удалённого пользователя."""
    return UserService.restore_user(db, user_id)