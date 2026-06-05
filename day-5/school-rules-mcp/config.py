"""Общие настройки MCP-сервера правил Школы 21."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
RULES_CACHE = DATA_DIR / "rules.md"
CHROMA_DIR = BASE_DIR / "chroma_db"

SITE_URL = "https://applicant.21-school.ru"
SOURCE_URL = f"{SITE_URL}/rules"
RULES_SLUG = "rules"
COLLECTION_NAME = "school21-rules"

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "512"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
SCORE_THRESHOLD = float(os.getenv("SCORE_THRESHOLD", "0.75"))
TOP_K = int(os.getenv("TOP_K", "5"))
EMBED_BATCH_SIZE = int(os.getenv("EMBED_BATCH_SIZE", "20"))

STRAPI_STATIC_PAGES_CHUNK_ID = "5118"


def _load_env_files() -> None:
    for path in (
        BASE_DIR / ".env",
        BASE_DIR.parent / ".env",
        BASE_DIR.parents[1] / ".env",
        Path(r"C:\Users\Ruslan\Documents\Cursor project\.env"),
    ):
        if path.exists():
            load_dotenv(path)


_load_env_files()


def get_gigachat_credentials() -> str:
    """Возвращает ключ авторизации GigaChat из окружения."""
    for key in ("GIGACHAT_CREDENTIALS", "GACHAT_CREDENTIALS", "GIGACHAT_AUTH_KEY"):
        value = os.getenv(key, "").strip()
        if value:
            return value
    raise RuntimeError(
        "GIGACHAT_CREDENTIALS не задан. "
        f"Добавьте ключ в {BASE_DIR / '.env'}"
    )
