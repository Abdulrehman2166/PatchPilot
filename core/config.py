"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


LLM_PROVIDER = os.getenv("LLM_PROVIDER", "mock").strip().lower()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-demo-secret")
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'patchpilot.db'}")


def get_database_url() -> str:
    """Return a database URL, resolving relative SQLite paths under PatchPilot."""
    if DATABASE_URL.startswith("sqlite:///") and not DATABASE_URL.startswith("sqlite:////"):
        relative = DATABASE_URL.removeprefix("sqlite:///")
        if not Path(relative).is_absolute():
            return f"sqlite:///{(BASE_DIR / relative).as_posix()}"
    return DATABASE_URL
