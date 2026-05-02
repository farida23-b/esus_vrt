from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import require_roles
from app.models.user import UserRole
from app.services.student_service import StudentService
from app.core.database import get_db

router = APIRouter(prefix="/statistics", tags=["Statistics"])

@router.get("/")
async def get_statistics(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    return StudentService.get_statistics(db)