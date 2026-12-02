from src.ClubStat.database.database import get_connection
from src.ClubStat.models.coach import Coach


def _map(row) -> Coach:
    return Coach(*row)


def create(name: str, surname: str, patronymic: str | None) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO coach (name, surname, patronymic) VALUES (?, ?, ?)",
        (name, surname, patronymic),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def get_by_id(coach_id: int) -> Coach | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT coach_id, name, surname, patronymic FROM coach WHERE coach_id = ?",
        (coach_id,),
    )
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_all() -> list[Coach]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT coach_id, name, surname, patronymic FROM coach ORDER BY surname, name"
    )
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def update(coach_id: int, name: str, surname: str, patronymic: str | None) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE coach
        SET name = ?, surname = ?, patronymic = ?
        WHERE coach_id = ?
        """,
        (name, surname, patronymic, coach_id),
    )
    conn.commit()
    conn.close()


def delete(coach_id: int) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM coach WHERE coach_id = ?", (coach_id,))
    conn.commit()
    conn.close()
