"""Carrega configurações a partir de variáveis de ambiente."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Raiz do projeto (pasta onde está este arquivo)
PROJECT_ROOT = Path(__file__).resolve().parent

load_dotenv(PROJECT_ROOT / ".env")


def _get_env(key: str, default: str | None = None) -> str | None:
    return os.environ.get(key, default)


GMAIL_USER = _get_env("GMAIL_USER")
GMAIL_PASSWORD = _get_env("GMAIL_PASSWORD")
EMAIL_TO = _get_env("EMAIL_TO") or GMAIL_USER

TELEGRAM_BOT_TOKEN = _get_env("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = _get_env("TELEGRAM_CHAT_ID")

CHECK_INTERVAL_HOURS = float(_get_env("CHECK_INTERVAL_HOURS", "1"))
REQUEST_TIMEOUT_SECONDS = int(_get_env("REQUEST_TIMEOUT_SECONDS", "30"))

# Arquivos
DATABASE_PATH = PROJECT_ROOT / "price_history.sqlite3"
PRODUCTS_JSON = PROJECT_ROOT / "products.json"

# Scraping
SCRAPER_MIN_DELAY_SECONDS = float(_get_env("SCRAPER_MIN_DELAY_SECONDS", "2"))
SCRAPER_MAX_DELAY_SECONDS = float(_get_env("SCRAPER_MAX_DELAY_SECONDS", "5"))
