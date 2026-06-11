from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

# ── 1. Подключаем настройки приложения ──────────────────────────────────────
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.config import settings
from app.core.database import Base

# ── 2. Импортируем ВСЕ модели — иначе Alembic их не увидит ──────────────────
from app.models.user import User
from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade
from app.models.attendance import Attendance
from app.models.schedule import Schedule
from app.models.document_request import DocumentRequest

# ── 3. Говорим Alembic: вот эталон схемы ────────────────────────────────────
target_metadata = Base.metadata

# ── 4. Берём URL базы из .env, а не из alembic.ini ──────────────────────────
config = context.config
config.set_main_option("sqlalchemy.url", settings.database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()