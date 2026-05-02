from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    project_name: str = "ЕСУС ВРТ"
    database_url: str = "postgresql://user:password@localhost:5432/dbname"
    jwt_secret_key: str = "very_big_secret_key"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
