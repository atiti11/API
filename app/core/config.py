# app/core/config.py
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # API Settings
    PROJECT_NAME: str = "API"
    API_V1_STR: str = "/v1"

    # Database Connections
    DATABASE_URL: str
    DATABASE_URL_BACKUP: Optional[str] = None

    # SMTP Settings
    SMTP_SERVER: str
    SMTP_PORT: int = 587
    SMTP_USERNAME: str
    SMTP_PASSWORD: str

    # Admin notification
    ADMIN_EMAIL: str

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
        "extra": "ignore",
    }


# Create a single instance
settings = Settings()  # type: ignore
