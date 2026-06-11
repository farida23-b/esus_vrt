from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.user import User, UserRole
from app.schemas.document_request import (
    DocumentRequestCreate,
    DocumentRequestResponse,
    DocumentRequestUpdate,
)
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["Documents"])

# Папка с шаблонами документов (создай app/static/templates/ и положи .docx шаблоны)
TEMPLATES_DIR = Path("app/static/templates")


@router.get("/templates", summary="Список шаблонов документов")
async def list_templates(
    current_user: User = Depends(
        require_roles(UserRole.STUDENT, UserRole.UNIVERSITY_STAFF, UserRole.ADMIN)
    ),
):
    """Список доступных шаблонов справок и выписок"""
    if not TEMPLATES_DIR.exists():
        return {"templates": []}
    files = [f.name for f in TEMPLATES_DIR.iterdir() if f.is_file()]
    return {"templates": files}


@router.get("/templates/{filename}/download")
async def download_template(
    filename: str,
    current_user: User = Depends(
        require_roles(UserRole.STUDENT, UserRole.UNIVERSITY_STAFF, UserRole.ADMIN)
    ),
):
    """Скачать шаблон документа"""
    file_path = TEMPLATES_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Шаблон '{filename}' не найден")
    return FileResponse(path=file_path, filename=filename, media_type="application/octet-stream")


# ── Заявки студентов ────────────────────────────────────────────────────────

@router.post("/requests/", response_model=DocumentRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_request(
    request_data: DocumentRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT)),
):
    """Студент подаёт заявку на документ"""
    return DocumentService.create_request(db, request_data, student_username=current_user.username)


@router.get("/requests/me", response_model=List[DocumentRequestResponse])
async def get_my_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT)),
):
    """Студент смотрит статус своих заявок"""
    return DocumentService.get_requests_by_student_username(db, current_user.username)


@router.get("/requests/", response_model=List[DocumentRequestResponse])
async def get_all_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    """Деканат видит все входящие заявки"""
    return DocumentService.get_all_requests(db)


@router.put("/requests/{request_id}", response_model=DocumentRequestResponse)
async def update_request_status(
    request_id: int,
    update_data: DocumentRequestUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    """Деканат одобряет или отклоняет заявку"""
    return DocumentService.update_request(db, request_id, update_data)