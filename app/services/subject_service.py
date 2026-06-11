from datetime import datetime
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.subject import Subject
from app.schemas.subject import SubjectCreate, SubjectUpdate


class SubjectService:

    @staticmethod
    def get_all(
        db: Session,
        university_name: Optional[str] = None,
        group_name: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
    ) -> List[Subject]:
        """Список активных дисциплин с фильтрацией"""
        query = db.query(Subject).filter(Subject.is_deleted == False)

        if university_name:
            query = query.filter(Subject.university_name == university_name)
        if group_name:
            query = query.filter(Subject.group_name == group_name)

        return query.offset(offset).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, subject_id: int) -> Subject:
        subject = (
            db.query(Subject)
            .filter(Subject.id == subject_id, Subject.is_deleted == False)
            .first()
        )
        if not subject:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Дисциплина с ID {subject_id} не найдена",
            )
        return subject

    @staticmethod
    def create(db: Session, data: SubjectCreate) -> Subject:
        # Проверяем: нет ли уже такой же активной дисциплины в этой группе
        exists = (
            db.query(Subject)
            .filter(
                Subject.name == data.name,
                Subject.group_name == data.group_name,
                Subject.university_name == data.university_name,
                Subject.is_deleted == False,
            )
            .first()
        )
        if exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Дисциплина '{data.name}' уже существует для группы {data.group_name}",
            )

        subject = Subject(**data.model_dump())
        db.add(subject)
        db.commit()
        db.refresh(subject)
        return subject

    @staticmethod
    def update(db: Session, subject_id: int, data: SubjectUpdate) -> Subject:
        subject = SubjectService.get_by_id(db, subject_id)

        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(subject, key, value)

        subject.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(subject)
        return subject

    @staticmethod
    def soft_delete(db: Session, subject_id: int) -> Subject:
        """
        Мягкое удаление: is_deleted=True, deleted_at=now.
        Связанные оценки и посещаемость остаются в БД нетронутыми.
        """
        subject = SubjectService.get_by_id(db, subject_id)

        subject.is_deleted = True
        subject.deleted_at = datetime.utcnow()
        db.commit()
        db.refresh(subject)
        return subject

    @staticmethod
    def restore(db: Session, subject_id: int) -> Subject:
        """Восстановить удалённую дисциплину"""
        subject = (
            db.query(Subject)
            .filter(Subject.id == subject_id, Subject.is_deleted == True)
            .first()
        )
        if not subject:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Удалённая дисциплина с ID {subject_id} не найдена",
            )

        subject.is_deleted = False
        subject.deleted_at = None
        subject.updated_at = datetime.now(datetime.timezone.utc)
        db.commit()
        db.refresh(subject)
        return subject