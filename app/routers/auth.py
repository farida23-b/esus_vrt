from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_active_user
from app.core.database import get_db
from app.core.security import create_access_token
from app.models.user import UserRole
from app.schemas.token import Token
from app.schemas.user import UserResponse, UserRegister
from app.services.user_service import UserService
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])


# @router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
# async def register_user(
#     user_data: UserRegister,
#     db: Session = Depends(get_db),
# ):
#     """Публичная регистрация пользователя - роль автоматически STUDENT"""
#     return UserService.register_user(db, user_data)


@router.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = UserService.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неправильное имя пользователя или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role.value},
        expires_delta=access_token_expires,
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
async def read_current_user(current_user=Depends(get_current_active_user)):
    return current_user
