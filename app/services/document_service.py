from typing import List
from fastapi import HTTPException
from sqlalchemy.orm import Session
 
from app.models.document_request import DocumentRequest
from app.models.student import Student
from app.schemas.document_request import DocumentRequestCreate, DocumentRequestUpdate
 
 
class DocumentService:
 
    @staticmethod
    def _active(db: Session):
        return db.query(DocumentRequest).filter(DocumentRequest.is_deleted == False)
 
    @staticmethod
    def create_request(db: Session, data: DocumentRequestCreate, student_username: str) -> DocumentRequest:
        from app.models.user import User
        user = db.query(User).filter(User.username == student_username, User.is_deleted == False).first()
        if not user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        student = db.query(Student).filter(Student.email == user.email, Student.is_deleted == False).first()
        if not student:
            raise HTTPException(status_code=404, detail="Профиль студента не найден. Обратитесь в деканат.")
        record = DocumentRequest(student_id=student.id, **data.model_dump())
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
 
    @staticmethod
    def get_requests_by_student_username(db: Session, username: str) -> List[DocumentRequest]:
        from app.models.user import User
        user = db.query(User).filter(User.username == username, User.is_deleted == False).first()
        if not user:
            return []
        student = db.query(Student).filter(Student.email == user.email, Student.is_deleted == False).first()
        if not student:
            return []
        return DocumentService._active(db).filter(DocumentRequest.student_id == student.id).all()
 
    @staticmethod
    def get_all_requests(db: Session) -> List[DocumentRequest]:
        return DocumentService._active(db).order_by(DocumentRequest.created_at.desc()).all()
 
    @staticmethod
    def update_request(db: Session, request_id: int, update_data: DocumentRequestUpdate) -> DocumentRequest:
        record = DocumentService._active(db).filter(DocumentRequest.id == request_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Заявка не найдена")
        for key, value in update_data.model_dump(exclude_unset=True).items():
            setattr(record, key, value)
        db.commit()
        db.refresh(record)
        return record