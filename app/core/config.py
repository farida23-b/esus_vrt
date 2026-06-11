from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
import os
import secrets


class Settings(BaseSettings):
    project_name: str = "ЕСУС ВРТ"
    database_url: str = "postgresql://user:password@localhost:5432/esus_vrt_db"
    jwt_secret_key: str = "keep_it_secret_and_safe"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    university_options: list[str] = Field(
        default_factory=lambda: [
            "Таджикский национальный университет",
            "Таджикский технический университет",
            "Российско-Таджикский (Славянский) университет",
            "Таджикский государственный медицинский университет",
            "Худжандский Политехнический институт Таджикского Технического Университета",
        ]
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()

# Fail fast if no JWT secret provided in production. For local/dev (DEBUG=true)
# allow generating a high-entropy temporary secret to ease development.
if not settings.jwt_secret_key:
    debug_val = os.getenv("DEBUG", "false").lower()
    if debug_val in ("1", "true", "yes"):
        settings.jwt_secret_key = secrets.token_urlsafe(32)
    else:
        raise RuntimeError(
            "JWT_SECRET_KEY is not set. Set the JWT_SECRET_KEY environment variable."
        )
