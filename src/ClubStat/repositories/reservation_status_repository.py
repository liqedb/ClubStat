from src.ClubStat.database.database import get_connection
from src.ClubStat.models.reservation_status import ReservationStatus


def _map(row) -> ReservationStatus:
    return ReservationStatus(*row)


def get_all() -> list[ReservationStatus]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT reservation_status_id, name FROM reservation_status ORDER BY reservation_status_id"
    )
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def get_by_id(status_id: int) -> ReservationStatus | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT reservation_status_id, name FROM reservation_status WHERE reservation_status_id = ?",
        (status_id,),
    )
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None
