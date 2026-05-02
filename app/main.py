from fastapi import FastAPI

# Правильный импорт - импортируем router, а не весь модуль
from app.routers.students import router as students_router
from app.routers.statistics import router as statistics_router
from app.routers.users import router as users_router
from app.routers.auth import router as auth_router
from app.core.database import engine, Base

# Создаем таблицы в БД при запуске (в реальном проекте используйте Alembic)
Base.metadata.create_all(bind=engine)

# Создаем приложение FastAPI
app = FastAPI(
    title="ЕСУС ВРТ - Единая система учёта студентов",
    description="API для управления студентами в вузах Республики Таджикистан",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Подключаем роутеры - используем переменные students_router и statistics_router
app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(students_router, prefix="/api/v1")
app.include_router(statistics_router, prefix="/api/v1")



@app.get("/")
async def root():
    return {
        "message": "Добро пожаловать в Единую систему учёта студентов Республики Таджикистан",
        "version": "1.0.0",
        "documentation": "/api/docs",
        "endpoints": {
            "students": "/api/v1/students",
            "statistics": "/api/v1/statistics",
            "users": "/api/v1/users"
        }
    }

@app.get("/health")
async def health_check():
    """Проверка работоспособности"""
    return {
        "status": "healthy",
        "database": "connected, SQLite",
    }