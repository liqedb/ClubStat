from src.ClubStat.database.database import get_connection
from src.ClubStat.models.users import User

_COLUMNS = "user_id, name, surname, patronymic, login, password, user_role"


def _map(row) -> User:
    return User(*row)


def create(name: str, surname: str, patronymic: str | None,
           login: str, password_hash: str, user_role: int) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO users (name, surname, patronymic, login, password, user_role)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (name, surname, patronymic, login, password_hash, user_role),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def get_by_id(user_id: int) -> User | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"SELECT {_COLUMNS} FROM users WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_by_login(login: str) -> User | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"SELECT {_COLUMNS} FROM users WHERE login = ?", (login,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_all() -> list[User]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"SELECT {_COLUMNS} FROM users ORDER BY surname, name")
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def update_password(user_id: int, password_hash: str) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET password = ? WHERE user_id = ?",
        (password_hash, user_id),
    )
    conn.commit()
    conn.close()
