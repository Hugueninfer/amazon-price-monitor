"""Persistência do histórico de preços em SQLite."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from config import DATABASE_PATH


def init_db(path: Path | None = None) -> None:
    """Cria o arquivo SQLite e a tabela price_history se não existirem."""
    db_path = path or DATABASE_PATH
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with _connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_url TEXT NOT NULL,
                title TEXT,
                price REAL,
                checked_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_price_history_url_time
            ON price_history (product_url, checked_at DESC)
            """
        )


@contextmanager
def _connection(path: Path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def save_price(
    product_url: str,
    title: str | None,
    price: float | None,
    db_path: Path | None = None,
) -> None:
    """Registra uma verificação de preço."""
    path = db_path or DATABASE_PATH
    init_db(path)
    now = datetime.now(timezone.utc).isoformat()
    with _connection(path) as conn:
        conn.execute(
            """
            INSERT INTO price_history (product_url, title, price, checked_at)
            VALUES (?, ?, ?, ?)
            """,
            (product_url, title, price, now),
        )


def get_last_price(product_url: str, db_path: Path | None = None) -> float | None:
    """Último preço conhecido para a URL (antes da verificação atual)."""
    path = db_path or DATABASE_PATH
    if not path.exists():
        return None
    with _connection(path) as conn:
        row = conn.execute(
            """
            SELECT price FROM price_history
            WHERE product_url = ? AND price IS NOT NULL
            ORDER BY checked_at DESC
            LIMIT 1
            """,
            (product_url,),
        ).fetchone()
    if row is None or row["price"] is None:
        return None
    return float(row["price"])
