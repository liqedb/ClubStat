from dataclasses import dataclass


@dataclass
class Reservation:
    reservation_id: int
    admin_id: int | None
    visitor_id: int
    workout_id: int
    reservation_date: str
    status: int
    # служебные поля: заполняются запросами с JOIN, в БД не хранятся
    status_name: str | None = None
    visitor_full_name: str | None = None
    workout_name: str | None = None
