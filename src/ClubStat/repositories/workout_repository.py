from src.ClubStat.database.database import get_connection
from src.ClubStat.models.workout import Workout


def _map(row) -> Workout:
    return Workout(*row)


def create(name: str, description: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO workout (name, description) VALUES (?, ?)",
        (name, description),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def get_by_id(workout_id: int) -> Workout | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT workout_id, name, description FROM workout WHERE workout_id = ?",
        (workout_id,),
    )
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_all() -> list[Workout]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT workout_id, name, description FROM workout ORDER BY name")
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def update(workout_id: int, name: str, description: str) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE workout SET name = ?, description = ? WHERE workout_id = ?",
        (name, description, workout_id),
    )
    conn.commit()
    conn.close()


def delete(workout_id: int) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM workout WHERE workout_id = ?", (workout_id,))
    conn.commit()
    conn.close()
