from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_active_user, require_roles
from app.core.university_options import UNIVERSITY_OPTIONS
from app.models.student import StudentStatus
from app.models.user import User, UserRole
from app.schemas.student import StudentCreate, StudentResponse, StudentUpdate
from app.services.student_service import StudentService

router = APIRouter(prefix="/students", tags=["Students"])


@router.get("/", response_model=List[StudentResponse])
async def get_all_students(
    limit: int = Query(10, ge=1, le=100, description="Количество записей"),
    offset: int = Query(0, ge=0, description="Смещение для пагинации"),
    university: Optional[str] = Query(
        None,
        description="Фильтр по вузу",
        json_schema_extra={"enum": UNIVERSITY_OPTIONS},
    ),
    status_filter: Optional[StudentStatus] = Query(
        None,
        alias="status",
        description="Фильтр по статусу",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return StudentService.get_all_students(
        db,
        limit=limit,
        offset=offset,
        university=university,
        status_filter=status_filter,
    )


@router.get("/search/by-name", response_model=List[StudentResponse])
async def search_students_by_name(
    first_name: Optional[str] = Query(None, min_length=2),
    last_name: Optional[str] = Query(None, min_length=2),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    results = StudentService.search_by_name(db, first_name, last_name)
    if not results:
        return []
    return results


@router.get("/by-passport/{passport_number}", response_model=StudentResponse)
async def get_student_by_passport(
    passport_number: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return StudentService.get_by_passport(db, passport_number)


@router.get("/{student_id}", response_model=StudentResponse)
async def get_student_by_id(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return StudentService.get_student_by_id(db, student_id)


@router.get("/university/{university_name}")
async def get_students_by_university(
    university_name: str,
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    students, total = StudentService.get_students_by_university(
        db,
        university_name=university_name,
        limit=limit,
        offset=offset,
    )
    students_data = [StudentResponse.model_validate(student).model_dump() for student in students]
    return {
        "university": university_name,
        "total": total,
        "students": students_data,
    }


@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
async def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    return StudentService.create_student(db, student)


@router.put("/{student_id}", response_model=StudentResponse)
async def update_student(
    student_id: int,
    student_update: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    return StudentService.update_student(db, student_id, student_update)

@router.get("/deleted", response_model=List[StudentResponse])
async def get_deleted_students(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Список мягко удалённых студентов. Только для администратора."""
    return StudentService.get_deleted_students(db)


@router.delete("/{student_id}")
async def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    deleted_student = StudentService.delete_student(db, student_id)
    return {
        "message": f"Студент {deleted_student.first_name} {deleted_student.last_name} успешно удален",
        "deleted_id": student_id,
    }


@router.post("/{student_id}/restore", response_model=StudentResponse)
async def restore_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Восстановить мягко удалённого студента."""
    return StudentService.restore_student(db, student_id)

@router.post(
    "/",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать студента",                        # короткое название в Swagger
    description="Создаёт новую запись студента. Доступно деканату и администратору.",
    responses={
        201: {"description": "Студент успешно создан"},
        400: {"description": "Студент с таким паспортом уже существует"},
        403: {"description": "Недостаточно прав"},
    },
)
async def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)),
):
    """
    Создаёт нового студента в системе ЕСУС ВРТ.
 
    - **first_name**: имя (минимум 2 символа)
    - **last_name**: фамилия (минимум 2 символа)
    - **passport_number**: 9 символов латиницей и цифрами (пример: AB1234567)
    - **phone**: формат +992XXXXXXXXX
    - **enrollment_year**: год поступления от 2020 до текущего года
    """
    from app.services.student_service import StudentService
    return StudentService.create_student(db, student)
 
 
# ── Как выглядит документация в Swagger ──────────────────────────────────────
# После запуска сервера открой:
#   http://localhost:8000/api/docs     — Swagger UI (интерактивный)
#   http://localhost:8000/api/redoc    — ReDoc (читабельный)
#
# Swagger автоматически строит документацию из:
#   1. Аннотаций типов (StudentCreate, StudentResponse)
#   2. Pydantic-схем (поля, валидаторы, примеры)
#   3. Docstring функций
#   4. Параметров response_model, summary, description, responses