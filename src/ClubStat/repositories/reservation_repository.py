from src.ClubStat.constants import STATUS_ACTIVE
from src.ClubStat.database.database import get_connection
from src.ClubStat.models.reservation import Reservation

_BASE = """
    SELECT reservation_id, admin_id, visitor_id, workout_id, reservation_date, status
    FROM reservation
"""

# Запрос с JOIN: дополнительно возвращает служебные поля модели
_DETAILED = """
    SELECT r.reservation_id, r.admin_id, r.visitor_id, r.workout_id,
           r.reservation_date, r.status,
           s.name,
           u.surname || ' ' || u.name,
           w.name
    FROM reservation r
    JOIN reservation_status s ON s.reservation_status_id = r.status
    JOIN users u ON u.user_id = r.visitor_id
    JOIN workout w ON w.workout_id = r.workout_id
"""


def _map(row) -> Reservation:
    return Reservation(*row)


def create(visitor_id: int, workout_id: int, reservation_date: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO reservation (admin_id, visitor_id, workout_id, reservation_date, status)
        VALUES (NULL, ?, ?, ?, ?)
        """,
        (visitor_id, workout_id, reservation_date, STATUS_ACTIVE),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def get_by_id(reservation_id: int) -> Reservation | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(_BASE + " WHERE reservation_id = ?", (reservation_id,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_all() -> list[Reservation]:
    """Все бронирования с названиями статуса, посетителя и занятия."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(_DETAILED + " ORDER BY r.reservation_date DESC")
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def get_by_visitor(visitor_id: int) -> list[Reservation]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        _DETAILED + " WHERE r.visitor_id = ? ORDER BY r.reservation_date DESC",
        (visitor_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def count_active(workout_id: int, reservation_date: str) -> int:
    """Сколько активных записей уже есть на занятие в указанное время."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT COUNT(*) FROM reservation
        WHERE workout_id = ? AND reservation_date = ? AND status = ?
        """,
        (workout_id, reservation_date, STATUS_ACTIVE),
    )
    count = cur.fetchone()[0]
    conn.close()
    return count


def exists_active(visitor_id: int, workout_id: int, reservation_date: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT 1 FROM reservation
        WHERE visitor_id = ? AND workout_id = ? AND reservation_date = ? AND status = ?
        LIMIT 1
        """,
        (visitor_id, workout_id, reservation_date, STATUS_ACTIVE),
    )
    found = cur.fetchone() is not None
    conn.close()
    return found


def count_by_workout(workout_id: int) -> int:
    """Сколько бронирований (любого статуса) ссылается на занятие."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM reservation WHERE workout_id = ?", (workout_id,))
    count = cur.fetchone()[0]
    conn.close()
    return count


def set_status(reservation_id: int, status: int, admin_id: int | None) -> None:
    """Смена статуса. Используется и для логического удаления (отмены)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE reservation
        SET status = ?, admin_id = ?
        WHERE reservation_id = ?
        """,
        (status, admin_id, reservation_id),
    )
    conn.commit()
    conn.close()
