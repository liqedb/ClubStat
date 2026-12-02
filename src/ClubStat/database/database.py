"""Подключение к базе данных SQLite."""
import os
import sqlite3
from pathlib import Path

# Файл БД лежит в корне проекта (рядом с папкой src)
DEFAULT_DB_PATH = Path(__file__).resolve().parents[3] / "clubstat.db"


def get_db_path() -> Path:
    """Путь к БД. Можно переопределить переменной окружения CLUBSTAT_DB (нужно для тестов)."""
    return Path(os.environ.get("CLUBSTAT_DB", DEFAULT_DB_PATH))


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(get_db_path())
    conn.execute("PRAGMA foreign_keys = ON")  # в SQLite внешние ключи по умолчанию выключены
    return conn
