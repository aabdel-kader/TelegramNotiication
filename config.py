from __future__ import annotations

import os
from pydantic import BaseModel
from dotenv import load_dotenv

# Load .env file
load_dotenv()


class Settings(BaseModel):
    database_url: str = "sqlite:///./siwa.db"
    seed_database: bool = True
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    telegram_notification: bool = True
    gmail_notification: bool = False
    manager_email: str = "manager@example.com"
    manager_telegram_id: str | None = None
    gmail_user: str | None = None
    gmail_app_password: str | None = None
    secret_key: str = "SECRET"


def get_settings() -> Settings:
    return Settings(
        database_url=os.getenv("DATABASE_URL", "sqlite:///./siwa.db"),
        seed_database=os.getenv("SEED_DATABASE", "true").lower() == "true",
        telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN") or None,
        telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID") or None,
        telegram_notification=os.getenv("TELEGRAM_NOTIFICATION", "true").lower() == "true",
        gmail_notification=os.getenv("GMAIL_NOTIFICATION", "false").lower() == "true",
        manager_email=os.getenv("MANAGER_EMAIL", "manager@example.com"),
        manager_telegram_id=os.getenv("MANAGER_TELEGRAM_ID") or None,
        gmail_user=os.getenv("GMAIL_USER") or None,
        gmail_app_password=os.getenv("GMAIL_APP_PASSWORD") or None,
        secret_key=os.getenv("SECRET_KEY", "SECRET"),
    )
