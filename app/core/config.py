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

    # Email sending (Resend, https://resend.com)
    RESEND_API_KEY: str
    # Sender, must be on a domain verified in Resend, e.g. "Name <name@example.com>"
    EMAIL_FROM: str

    # Admin notification
    ADMIN_EMAIL: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Create a single instance
settings = Settings()  # type: ignore
