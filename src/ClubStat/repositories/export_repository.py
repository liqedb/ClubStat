"""SQL-запросы для выгрузки данных (лабораторная работа №5).

Описание выгрузки (ExportSpec) полностью задаёт, ЧТО выгружать:
  * query       - главный запрос по выбранной таблице (с JOIN на связанные таблицы);
  * collections - дополнительные запросы для вложенных списков («один ко многим»).

Правило именования столбцов в главном запросе: двойное подчёркивание в псевдониме
задаёт вложенность. Например, `visitor__name` попадёт в объект visitor, поле name.
Чтобы выгрузить другую таблицу, достаточно описать новый ExportSpec - код сервиса
и форматов менять не нужно.

Пароли (хеши) в выгрузку не попадают намеренно.
"""
from dataclasses import dataclass, field

from src.ClubStat.database.database import get_connection


@dataclass
class NestedCollection:
    """Вложенный список, который подставляется по пути path (через точку)."""
    path: str          # куда положить список, например "workout.coaches"
    query: str         # запрос с одним параметром "?"
    param_path: str    # откуда взять значение параметра, например "workout.workout_id"


@dataclass
class ExportSpec:
    root: str          # имя корневого элемента в XML (множественное число)
    item: str          # имя элемента одной записи в XML
    query: str
    collections: list[NestedCollection] = field(default_factory=list)


# Таблица reservation: связана с users (посетитель и админ), workout и reservation_status;
# занятие связано с тренерами через coach_workout (многие ко многим).
RESERVATION_EXPORT = ExportSpec(
    root="reservations",
    item="reservation",
    query="""
        SELECT r.reservation_id,
               r.reservation_date,
               s.reservation_status_id AS status__id,
               s.name                  AS status__name,
               v.user_id               AS visitor__user_id,
               v.login                 AS visitor__login,
               v.surname               AS visitor__surname,
               v.name                  AS visitor__name,
               v.patronymic            AS visitor__patronymic,
               w.workout_id            AS workout__workout_id,
               w.name                  AS workout__name,
               w.description           AS workout__description,
               a.user_id               AS admin__user_id,
               a.login                 AS admin__login,
               a.surname               AS admin__surname,
               a.name                  AS admin__name
        FROM reservation r
        JOIN reservation_status s ON s.reservation_status_id = r.status
        JOIN users v              ON v.user_id = r.visitor_id
        JOIN workout w            ON w.workout_id = r.workout_id
        LEFT JOIN users a         ON a.user_id = r.admin_id
        ORDER BY r.reservation_id
    """,
    collections=[
        NestedCollection(
            path="workout.coaches",
            query="""
                SELECT c.coach_id, c.surname, c.name, c.patronymic
                FROM coach c
                JOIN coach_workout cw ON cw.coach_id = c.coach_id
                WHERE cw.workout_id = ?
                ORDER BY c.surname, c.name
            """,
            param_path="workout.workout_id",
        ),
    ],
)


def fetch(query: str, params: tuple = ()) -> tuple[list[str], list[dict]]:
    """Выполняет запрос и возвращает (имена столбцов, строки в виде словарей)."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(query, params)
        columns = [d[0] for d in cur.description]
        rows = [dict(zip(columns, row)) for row in cur.fetchall()]
    finally:
        conn.close()
    return columns, rows
