# ЕСУС ВРТ — Единая система учёта студентов вузов Республики Таджикистан

Backend-платформа для централизованного учёта студентов всех вузов РТ.  
Разработана на **FastAPI + PostgreSQL**, реализует REST API с JWT-аутентификацией.

---

## Стек технологий

| Компонент       | Технология              |
|-----------------|-------------------------|
| Backend         | Python 3.12, FastAPI    |
| База данных      | PostgreSQL 16           |
| ORM             | SQLAlchemy 2.0          |
| Аутентификация  | JWT (PyJWT + passlib)   |
| Миграции        | Alembic                 |
| Контейнеризация | Docker + Docker Compose |
| Документация    | Swagger UI / ReDoc      |
| Тестирование    | pytest                  |

---

## Роли пользователей

| Роль       | Доступ                                              |
|------------|-----------------------------------------------------|
| `admin`    | Полное управление системой                          |
| `staff`    | Деканат: студенты, группы, документы, отчёты        |
| `teacher`  | Оценки и посещаемость своих групп                   |
| `student`  | Личный кабинет: свои оценки, посещаемость, справки  |
| `ministry` | Аналитика и статистика по всем вузам                |

---

## Быстрый запуск

### Вариант 1 — через Docker (рекомендуется)

```bash
# 1. Клонируй репозиторий
git clone https://github.com/your/esus_vrt.git
cd esus_vrt

# 2. Создай .env
cp .env.example .env

# 3. Запусти
docker-compose up --build
```

Приложение будет доступно на `http://localhost:8000`

### Вариант 2 — локально

```bash
# 1. Установи зависимости
pip install -r requirements.txt

# 2. Создай .env и укажи DATABASE_URL

# 3. Применить миграции
alembic upgrade head

# 4. Запустить
uvicorn app.main:app --reload
```

---

## Документация API

После запуска открой в браузере:

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **Аналитика**: http://localhost:8000/api/v1/analytics/dashboard

---

## Тестирование

```bash
pytest tests/ -v
```

---

## Структура проекта

```
esus_vrt/
├── app/
│   ├── main.py              # Точка входа
│   ├── core/                # Конфигурация, БД, безопасность
│   ├── models/              # SQLAlchemy модели
│   ├── schemas/             # Pydantic схемы
│   ├── routers/             # API маршруты
│   └── services/            # Бизнес-логика
├── tests/                   # Тесты
├── alembic/                 # Миграции
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── requirements.txt
```

---

## Основные эндпоинты

| Метод  | URL                              | Роль            | Описание                     |
|--------|----------------------------------|-----------------|------------------------------|
| POST   | `/api/v1/auth/token`             | Все             | Получить JWT токен           |
| POST   | `/api/v1/auth/register`          | Все             | Регистрация (роль: student)  |
| GET    | `/api/v1/students/`              | Все авторизованные | Список студентов          |
| POST   | `/api/v1/import/students`        | admin, staff    | Массовая загрузка из CSV     |
| GET    | `/api/v1/analytics/dashboard`    | admin, staff, ministry | HTML-дашборд с графиками |
| GET    | `/api/v1/analytics/export`       | admin, ministry | Экспорт студентов в CSV      |
| POST   | `/api/v1/grades/`                | teacher         | Выставить оценку             |
| POST   | `/api/v1/attendance/`            | teacher         | Отметить посещаемость        |
| POST   | `/api/v1/documents/requests/`    | student         | Запрос справки               |