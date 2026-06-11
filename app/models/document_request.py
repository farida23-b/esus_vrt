import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.mixins import SoftDeleteMixin
 
 
class DocumentType(str, enum.Enum):
    REFERENCE = "справка"
    TRANSCRIPT = "выписка"
    ENROLLMENT_ORDER = "приказ о зачислении"
    EXPULSION_ORDER = "приказ об отчислении"
    ACADEMIC_LEAVE = "академический отпуск"
 
 
class DocumentStatus(str, enum.Enum):
    PENDING = "на рассмотрении"
    APPROVED = "одобрена"
    REJECTED = "отклонена"
    READY = "готова"
 
 
class DocumentRequest(Base, SoftDeleteMixin):
    __tablename__ = "document_requests"
 
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    doc_type = Column(SQLEnum(DocumentType), nullable=False)
    status = Column(SQLEnum(DocumentStatus), default=DocumentStatus.PENDING, nullable=False)
    comment = Column(Text, nullable=True)
    staff_note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
 
    student = relationship("Student", back_populates="document_requests")