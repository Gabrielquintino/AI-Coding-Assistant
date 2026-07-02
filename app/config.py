from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent


def _default_examples_dir() -> Path:
    raw_value = os.getenv("EXAMPLES_DIR")
    if raw_value:
        return Path(raw_value).resolve()
    return (BASE_DIR / "examples").resolve()


def _default_database_url() -> str:
    raw_value = os.getenv("DATABASE_URL")
    if raw_value:
        return raw_value

    database_path = (BASE_DIR / "data" / "app.db").resolve()
    return f"sqlite:///{database_path.as_posix()}"


class Settings(BaseModel):
    app_name: str = "ai-coding-assistant-demo"
    database_url: str = Field(default_factory=_default_database_url)
    examples_dir: Path = Field(default_factory=_default_examples_dir)
    openai_api_key: str | None = Field(default_factory=lambda: os.getenv("OPENAI_API_KEY"))
    openai_model: str = Field(default_factory=lambda: os.getenv("OPENAI_MODEL", "gpt-5.5"))
    chunk_size: int = 900
    chunk_overlap: int = 150


@lru_cache
def get_settings() -> Settings:
    return Settings()

