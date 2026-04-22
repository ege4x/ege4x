import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    bot_token: str = ""
    admin_id: Optional[int] = None
    database_path: str = "void_chat.db"

    def __post_init__(self):
        self.bot_token = os.getenv("BOT_TOKEN", "")
        self.admin_id = int(os.getenv("ADMIN_ID", 0)) if os.getenv("ADMIN_ID") else None


def load_settings() -> Settings:
    return Settings()