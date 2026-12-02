"""Связь «тренер — занятие» (многие ко многим)."""
from src.ClubStat.database.database import get_connection
from src.ClubStat.models.coach import Coach
from src.ClubStat.models.coach_workout import CoachWorkout


def _map(row) -> CoachWorkout:
    return CoachWorkout(*row)


def create(coach_id: int, workout_id: int) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO coach_workout (coach_id, workout_id) VALUES (?, ?)",
        (coach_id, workout_id),
    )
    conn.commit()
    conn.close()


def get_by_workout(workout_id: int) -> list[CoachWorkout]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT coach_workout_id, coach_id, workout_id
        FROM coach_workout
        WHERE workout_id = ?
        """,
        (workout_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def get_coaches_by_workout(workout_id: int) -> list[Coach]:
    """Тренеры, которые ведут указанное занятие."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT c.coach_id, c.name, c.surname, c.patronymic
        FROM coach c
        JOIN coach_workout cw ON cw.coach_id = c.coach_id
        WHERE cw.workout_id = ?
        ORDER BY c.surname, c.name
        """,
        (workout_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return [Coach(*r) for r in rows]


def delete_by_workout(workout_id: int) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM coach_workout WHERE workout_id = ?", (workout_id,))
    conn.commit()
    conn.close()


def delete_by_coach(coach_id: int) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM coach_workout WHERE coach_id = ?", (coach_id,))
    conn.commit()
    conn.close()
