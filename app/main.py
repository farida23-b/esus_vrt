from fastapi import FastAPI
from app.core.database import engine, Base
from app.core.config import settings

# Импортируем все модели, чтобы SQLAlchemy создал таблицы
import app.models  # noqa: F401 — регистрирует все модели

from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.students import router as students_router
from app.routers.statistics import router as statistics_router
from app.routers.grades import router as grades_router
from app.routers.attendance import router as attendance_router
from app.routers.schedule import router as schedule_router
from app.routers.documents import router as documents_router
from app.routers.analytics import router as analytics_router
from app.routers.import_students import router as import_router
from app.routers.subjects import router as subjects_router


# Создаём таблицы (в проде используй Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ЕСУС ВРТ — Единая система учёта студентов",
    description="""
**Centralized student management platform for universities of the Republic of Tajikistan.**

Roles: `admin` | `staff` (deanery) | `teacher` | `student` | `ministry`
    """,
    version="1.1.0",
    contact={"name": "Поддержка ЕСУС ВРТ", "email": "faridaboboeva6@gmail.com"},
    license_info={"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

PREFIX = "/api/v1"

app.include_router(auth_router,        prefix=PREFIX)
app.include_router(users_router,       prefix=PREFIX)
app.include_router(students_router,    prefix=PREFIX)
app.include_router(import_router,      prefix=PREFIX)
app.include_router(grades_router,      prefix=PREFIX)
app.include_router(attendance_router,  prefix=PREFIX)
app.include_router(schedule_router,    prefix=PREFIX)
app.include_router(documents_router,   prefix=PREFIX)
app.include_router(analytics_router,   prefix=PREFIX)
app.include_router(statistics_router,  prefix=PREFIX)   # старый, оставляем для совместимости
app.include_router(subjects_router,    prefix=PREFIX)

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Добро пожаловать в ЕСУС ВРТ",
        "version": "1.1.0",
        "docs": "/api/docs",
    }


@app.get("/health", tags=["Root"])
async def health():
    return {"status": "healthy"}

# from fastapi import FastAPI, HTTPException
# from fastapi.openapi.utils import get_openapi
# from typing import List
# from pathlib import Path
# from datetime import datetime

# from starlette.responses import FileResponse

# # Правильный импорт - импортируем router, а не весь модуль
# from app.routers.students import router as students_router
# from app.routers.statistics import router as statistics_router
# from app.routers.users import router as users_router
# from app.routers.auth import router as auth_router
# from app.core.database import engine, Base

# # Создаем таблицы в БД при запуске (в реальном проекте используйте Alembic)
# Base.metadata.create_all(bind=engine)

# # Создаем приложение FastAPI
# app = FastAPI(
#     title="ЕСУС ВРТ - Единая система учёта студентов",
#     description="""API для управления студентами в вузах Республики Таджикистан
#     Система позволяет:
#     - управлять данными студентов;
#     - вести учёт факультетов и групп;
#     - контролировать успеваемость;
#     - управлять ролями пользователей;
#     - обеспечивать авторизацию через JWT.
#     """,
#     version="1.0.0",
#     terms_of_service="https://example.com/terms/",
#     contact={
#         "name": "Поддержка ЕСУС ВРТ",
#         "email": "support@esus-vrt.tj",
#     },
#     license_info={
#         "name": "MIT License",
#         "url": "https://opensource.org/licenses/MIT"
#     },
    
#     # terms_of_service="http://example.com/terms/",
#     # contact= {
#     #     "name": "Contact for Support", 
#     #     "email": "dp@xforce.example.com"
#     # },
#     # license_info= {
#     #     "name": "Apache 2.0", "url":"https://www.apache.org/licenses/LICENSE-2.0.html"
#     # },
#     docs_url="/api/docs",
#     redoc_url="/api/redoc"
# )

# # Подключаем роутеры - используем переменные students_router и statistics_router
# app.include_router(auth_router, prefix="/api/v1")
# app.include_router(users_router, prefix="/api/v1")
# app.include_router(students_router, prefix="/api/v1")
# app.include_router(statistics_router, prefix="/api/v1")


# @app.get("/")
# async def root():
#     return {
#         "message": "Добро пожаловать в Единую систему учёта студентов Республики Таджикистан",
#         "version": "1.0.0",
#         "documentation": "/api/docs",
#         "endpoints": {
#             "students": "/api/v1/students",
#             "statistics": "/api/v1/statistics",
#             "users": "/api/v1/users"
#         }
#     }

# @app.get("/health")
# async def health_check():
#     """Проверка работоспособности"""
#     return {
#         "status": "healthy",
#         "database": "connected",
#     }