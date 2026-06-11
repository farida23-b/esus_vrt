from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
 
from app.core.security import get_password_hash, verify_password
from app.schemas.user import UserCreate, UserUpdate
from app.models.user import User, UserRole
 
 
class UserService:
 
    @staticmethod
    def _active(db: Session):
        return db.query(User).filter(User.is_deleted == False)
 
    @staticmethod
    def get_all_users(db: Session, limit: int = 10, offset: int = 0) -> List[User]:
        return UserService._active(db).offset(offset).limit(limit).all()
 
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User:
        user = UserService._active(db).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Пользователь с ID {user_id} не найден",
            )
        return user
 
    @staticmethod
    def get_user_by_username(db: Session, username: str) -> Optional[User]:
        # При аутентификации проверяем и is_deleted, и is_active
        return UserService._active(db).filter(User.username == username).first()
 
    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
        user = UserService.get_user_by_username(db, username)
        if not user or not verify_password(password, user.hashed_password):
            return None
        return user
 
    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        if UserService._active(db).filter(User.username == user_data.username).first():
            raise HTTPException(status_code=400, detail="Пользователь с таким именем уже существует")
        if UserService._active(db).filter(User.email == user_data.email).first():
            raise HTTPException(status_code=400, detail="Пользователь с таким email уже существует")
 
        db_user = User(
            username=user_data.username,
            email=user_data.email,
            full_name=user_data.full_name,
            role=user_data.role,
            is_active=user_data.is_active,
            hashed_password=get_password_hash(user_data.password),
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
 
    @staticmethod
    def register_user(db: Session, user_data) -> User:
        if UserService._active(db).filter(User.username == user_data.username).first():
            raise HTTPException(status_code=400, detail="Пользователь с таким именем уже существует")
        if UserService._active(db).filter(User.email == user_data.email).first():
            raise HTTPException(status_code=400, detail="Пользователь с таким email уже существует")
 
        db_user = User(
            username=user_data.username,
            email=user_data.email,
            full_name=user_data.full_name,
            role=UserRole.STUDENT,
            is_active=True,
            hashed_password=get_password_hash(user_data.password),
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
 
    @staticmethod
    def update_user(db: Session, user_id: int, update_data: UserUpdate) -> User:
        db_user = UserService.get_user_by_id(db, user_id)
        update_dict = update_data.model_dump(exclude_unset=True)
        if "password" in update_dict:
            update_dict["hashed_password"] = get_password_hash(update_dict.pop("password"))
        for key, value in update_dict.items():
            setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
        return db_user
 
    @staticmethod
    def delete_user(db: Session, user_id: int) -> User:
        """
        Мягкое удаление:
        - is_deleted = True  → скрыт из всех запросов
        - is_active = False  → не может войти в систему
        Данные и история остаются в БД.
        """
        db_user = UserService.get_user_by_id(db, user_id)
        db_user.soft_delete()
        db_user.is_active = False   # блокируем вход
        db.commit()
        return db_user
 
    @staticmethod
    def restore_user(db: Session, user_id: int) -> User:
        """Восстановить мягко удалённого пользователя"""
        user = db.query(User).filter(
            User.id == user_id, User.is_deleted == True
        ).first()
        if not user:
            raise HTTPException(status_code=404, detail="Удалённый пользователь не найден")
        user.restore()
        user.is_active = True
        db.commit()
        db.refresh(user)
        return user
 