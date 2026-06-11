from datetime import date
from typing import Any

from sqlalchemy.orm import Session

from app.models.student import Student, StudentStatus


class BulkImportService:

    @staticmethod
    def import_students(db: Session, rows: list[dict]) -> dict[str, Any]:
        """
        Обрабатывает строки CSV построчно.
        Сохраняет корректные строки, возвращает ошибки по проблемным.
        """
        created: list[str] = []    # ФИО созданных студентов
        errors: list[dict] = []    # {"row": N, "data": ..., "error": "..."}

        for index, row in enumerate(rows, start=2):  # start=2: строка 1 — заголовок
            row_num = index
            fio = f"{row.get('last_name', '')} {row.get('first_name', '')}"

            try:
                validated = BulkImportService._validate_row(db, row, row_num)
            except ValueError as e:
                errors.append({
                    "row": row_num,
                    "student": fio.strip() or "—",
                    "error": str(e),
                })
                continue

            # Генерируем номер зачётки
            last = db.query(Student).order_by(Student.id.desc()).first()
            next_id = (last.id + 1) if last else 1
            student_id_number = f"{validated['enrollment_year']}-{next_id:04d}"

            db_student = Student(
                student_id=student_id_number,
                status=StudentStatus.STUDYING,
                **validated,
            )
            db.add(db_student)

            try:
                db.flush()   # проверяем уникальные ограничения сразу
            except Exception as e:
                db.rollback()
                errors.append({
                    "row": row_num,
                    "student": fio.strip(),
                    "error": "Ошибка сохранения (возможно, паспорт или email уже существует)",
                })
                continue

            created.append(fio.strip())

        db.commit()

        return {
            "total_rows": len(rows),
            "created": len(created),
            "skipped": len(errors),
            "errors": errors,
            "message": (
                f"Успешно загружено {len(created)} студентов."
                + (f" Пропущено {len(errors)} строк с ошибками." if errors else "")
            ),
        }

    @staticmethod
    def _validate_row(db: Session, row: dict, row_num: int) -> dict:
        """Валидирует одну строку CSV и возвращает готовый dict для модели."""
        import re

        errors = []

        # ── Обязательные текстовые поля ─────────────────────────────────────
        last_name = row.get("last_name", "").strip()
        first_name = row.get("first_name", "").strip()
        if len(last_name) < 2:
            errors.append("фамилия слишком короткая")
        if len(first_name) < 2:
            errors.append("имя слишком короткое")

        # ── Дата рождения ────────────────────────────────────────────────────
        birth_date_raw = row.get("birth_date", "").strip()
        birth_date = None
        try:
            birth_date = date.fromisoformat(birth_date_raw)
        except ValueError:
            errors.append(f"неверный формат даты рождения '{birth_date_raw}' (нужен YYYY-MM-DD)")

        # ── Паспорт ──────────────────────────────────────────────────────────
        passport = row.get("passport_number", "").strip().upper()
        if not re.fullmatch(r"[A-Z0-9]{9}", passport):
            errors.append(f"паспорт '{passport}' должен содержать ровно 9 букв/цифр (латиница)")
        elif db.query(Student).filter(Student.passport_number == passport).first():
            errors.append(f"студент с паспортом {passport} уже существует в системе")

        # ── Телефон ──────────────────────────────────────────────────────────
        phone = row.get("phone", "").strip()
        if not re.fullmatch(r"\+992[0-9]{9}", phone):
            errors.append(f"телефон '{phone}' должен быть в формате +992XXXXXXXXX")

        # ── Email ────────────────────────────────────────────────────────────
        email = row.get("email", "").strip().lower()
        if not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", email):
            errors.append(f"некорректный email '{email}'")

        # ── Год поступления ──────────────────────────────────────────────────
        enrollment_year_raw = row.get("enrollment_year", "").strip()
        enrollment_year = None
        try:
            enrollment_year = int(enrollment_year_raw)
            if not (2000 <= enrollment_year <= date.today().year):
                errors.append(f"год поступления {enrollment_year} вне допустимого диапазона")
        except ValueError:
            errors.append(f"год поступления '{enrollment_year_raw}' должен быть числом")

        # ── Обязательные строковые поля ──────────────────────────────────────
        university_name = row.get("university_name", "").strip()
        faculty_name = row.get("faculty_name", "").strip()
        group_name = row.get("group_name", "").strip()
        if not university_name:
            errors.append("не указан вуз")
        if not faculty_name:
            errors.append("не указан факультет")
        if not group_name:
            errors.append("не указана группа")

        if errors:
            raise ValueError("; ".join(errors))

        return {
            "first_name": first_name,
            "last_name": last_name,
            "middle_name": row.get("middle_name", "").strip() or None,
            "birth_date": birth_date,
            "passport_number": passport,
            "phone": phone,
            "email": email,
            "university_name": university_name,
            "faculty_name": faculty_name,
            "group_name": group_name,
            "enrollment_year": enrollment_year,
        }