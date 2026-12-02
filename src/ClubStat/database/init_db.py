"""Создание и первичное наполнение базы данных.

В новой базе есть только справочники (роли, статусы) и один администратор.
Пересоздать БД с нуля (все данные будут удалены):
    python3 -m src.ClubStat.database.init_db
"""
from pathlib import Path

from src.ClubStat.constants import ROLE_ADMIN_ID
from src.ClubStat.database.database import get_connection
from src.ClubStat.security import hash_password

SCHEMA_PATH = Path(__file__).with_name("schema.sql")

# Единственный пользователь новой базы. Пароль лучше сменить после первого входа.
DEFAULT_ADMIN = {
    "name": "Админ",
    "surname": "Системы",
    "login": "admin",
    "password": "admin123",
}                      


def _create_admin(conn) -> None:
    """Пароль хешируется, поэтому администратор добавляется в Python, а не в SQL."""
    conn.execute(
        "INSERT INTO users (name, surname, patronymic, login, password, user_role) "
        "VALUES (?, ?, NULL, ?, ?, ?)",
        (
            DEFAULT_ADMIN["name"],
            DEFAULT_ADMIN["surname"],
            DEFAULT_ADMIN["login"],
            hash_password(DEFAULT_ADMIN["password"]),
            ROLE_ADMIN_ID,
        ),
    )


def init_db() -> None:
    conn = get_connection()
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        _create_admin(conn)
        conn.commit()
    finally:
        conn.close()


def is_db_ready() -> bool:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'reservation'"
        ).fetchone()
        return row is not None
    finally:
        conn.close()


def ensure_db() -> None:
    """Создаёт БД при первом запуске. Существующие данные не трогает."""
    if not is_db_ready():
        init_db()


if __name__ == "__main__":
    init_db()
    print("База данных создана заново (только справочники и администратор admin).")
