"""Бизнес-логика бронирований."""
from datetime import datetime

from src.ClubStat.constants import (
    DATE_FORMAT, MAX_PARTICIPANTS, ROLE_ADMIN_ID, ROLE_VISITOR_ID,
    STATUS_ACTIVE, STATUS_CANCELLED, STATUS_COMPLETED,
)
from src.ClubStat.models.reservation import Reservation
from src.ClubStat.models.users import User
from src.ClubStat.repositories import reservation_repository, user_repository, workout_repository
from src.ClubStat.services.errors import ServiceError


def normalize_date(text: str) -> str:
    """Проверяет формат ГГГГ-ММ-ДД ЧЧ:ММ и возвращает строку в едином виде."""
    try:
        parsed = datetime.strptime((text or "").strip(), DATE_FORMAT)
    except ValueError:
        raise ServiceError("Неверный формат даты. Используйте ГГГГ-ММ-ДД ЧЧ:ММ, например 2026-12-01 18:00")
    return parsed.strftime(DATE_FORMAT)


def get_free_places(workout_id: int, reservation_date: str) -> int:
    taken = reservation_repository.count_active(workout_id, reservation_date)
    return max(MAX_PARTICIPANTS - taken, 0)


def is_workout_available(workout_id: int, reservation_date: str) -> bool:
    return get_free_places(workout_id, reservation_date) > 0


def create_reservation(visitor_id: int, workout_id: int, reservation_date: str) -> None:
    # порядок проверок соответствует блок-схеме «Алгоритм бронирования»
    user = user_repository.get_by_id(visitor_id)
    if not user or user.user_role != ROLE_VISITOR_ID:
        raise ServiceError("Только посетитель может записаться на занятие")

    if not workout_repository.get_by_id(workout_id):
        raise ServiceError("Такого занятия не существует")

    reservation_date = normalize_date(reservation_date)
    if datetime.strptime(reservation_date, DATE_FORMAT) < datetime.now():
        raise ServiceError("Нельзя записаться на занятие в прошлом")

    if reservation_repository.exists_active(visitor_id, workout_id, reservation_date):
        raise ServiceError("Вы уже записаны на это занятие в это время")

    if not is_workout_available(workout_id, reservation_date):
        raise ServiceError("Запись занята: свободных мест нет")

    reservation_repository.create(visitor_id, workout_id, reservation_date)


def get_my_reservations(visitor_id: int) -> list[Reservation]:
    return reservation_repository.get_by_visitor(visitor_id)


def get_all_reservations(actor: User) -> list[Reservation]:
    _require_admin(actor, "Просматривать все бронирования может только администратор")
    return reservation_repository.get_all()


def _require_admin(actor: User | None, message: str) -> None:
    if actor is None or actor.user_role != ROLE_ADMIN_ID:
        raise ServiceError(message)


def _get_reservation(reservation_id: int) -> Reservation:
    reservation = reservation_repository.get_by_id(reservation_id)
    if not reservation:
        raise ServiceError("Бронирование не найдено")
    return reservation


def cancel_reservation(actor: User, reservation_id: int) -> None:
    """Логическое удаление: статус меняется на «Отменена», запись остаётся в истории.

    Администратор может отменить любое бронирование, посетитель - только своё.
    """
    reservation = _get_reservation(reservation_id)

    if actor.user_role == ROLE_ADMIN_ID:
        admin_id = actor.user_id
    elif reservation.visitor_id == actor.user_id:
        admin_id = None
    else:
        raise ServiceError("Нельзя отменить чужое бронирование")

    if reservation.status != STATUS_ACTIVE:
        raise ServiceError("Отменить можно только активное бронирование")

    reservation_repository.set_status(reservation_id, STATUS_CANCELLED, admin_id)


def complete_reservation(actor: User, reservation_id: int) -> None:
    """Администратор отмечает, что посетитель пришёл на занятие."""
    _require_admin(actor, "Менять статус бронирования может только администратор")
    reservation = _get_reservation(reservation_id)
    if reservation.status != STATUS_ACTIVE:
        raise ServiceError("Завершить можно только активное бронирование")
    reservation_repository.set_status(reservation_id, STATUS_COMPLETED, actor.user_id)
