from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.document_request import DocumentType, DocumentStatus
 
class DocumentRequestCreate(BaseModel):
    doc_type: DocumentType
    comment: Optional[str] = None
 
class DocumentRequestUpdate(BaseModel):
    status: Optional[DocumentStatus] = None
    staff_note: Optional[str] = None
 
class DocumentRequestResponse(DocumentRequestCreate):
    id: int
    student_id: int
    status: DocumentStatus
    staff_note: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True