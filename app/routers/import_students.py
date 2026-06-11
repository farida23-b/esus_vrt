import csv
import io
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.user import User, UserRole
from app.services.bulk_service import BulkImportService

router = APIRouter(prefix="/import", tags=["Import"])

# Колонки, которые ожидаем в CSV
EXPECTED_COLUMNS = {
    "last_name", "first_name", "middle_name",
    "birth_date", "passport_number", "phone", "email",
    "university_name", "faculty_name", "group_name", "enrollment_year",
}


@router.get("/template")
async def download_csv_template(
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)
    ),
):
    """
    Скачать CSV-шаблон для массовой загрузки студентов.    git commit -m "Сохранить изменения"
    Заполните и загрузите через POST /import/students.
    """
    header = [
        "last_name", "first_name", "middle_name",
        "birth_date",        # формат: YYYY-MM-DD
        "passport_number",   # 9 символов: буквы и цифры, например AB1234567
        "phone",             # формат: +992XXXXXXXXX
        "email",
        "university_name",
        "faculty_name",
        "group_name",
        "enrollment_year",   # например: 2023
    ]
    example_row = [
        "Рахимов", "Алишер", "Бахтиёрович",
        "2003-05-15", "AB1234567", "+992901234567",
        "a.rahimov@example.com",
        "Таджикский технический университет",
        "Информационные технологии", "ИС-401", "2022",
    ]

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(header)
    writer.writerow(example_row)

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=students_template.csv"},
    )


@router.post("/students")
async def bulk_import_students(
    file: UploadFile = File(..., description="CSV-файл со списком студентов"),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.UNIVERSITY_STAFF)
    ),
):
    """
    Массовая загрузка студентов из CSV-файла.

    - Файл должен быть в кодировке UTF-8
    - Разделитель — запятая
    - Первая строка — заголовки (скачайте шаблон через GET /import/template)

    Возвращает: сколько создано, сколько пропущено, список ошибок по строкам.
    """
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Загрузите файл в формате .csv",
        )

    content = await file.read()
    try:
        text = content.decode("utf-8-sig")  # utf-8-sig снимает BOM от Excel
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Файл должен быть в кодировке UTF-8. Сохраните CSV через «Сохранить как → UTF-8».",
        )

    reader = csv.DictReader(io.StringIO(text))

    # Проверяем заголовки
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="Файл пустой или не содержит заголовков")

    missing = EXPECTED_COLUMNS - set(reader.fieldnames)
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"В файле отсутствуют колонки: {', '.join(sorted(missing))}",
        )

    rows = list(reader)
    if not rows:
        raise HTTPException(status_code=400, detail="Файл не содержит данных (только заголовки)")

    if len(rows) > 500:
        raise HTTPException(
            status_code=400,
            detail=f"За один раз можно загрузить не более 500 студентов. В файле: {len(rows)}.",
        )

    result = BulkImportService.import_students(db, rows)
    return result