"""Необязательное наполнение базы демонстрационными данными (для проверки выгрузки).

Запуск из корня проекта:  python3 -m src.ClubStat.demo_data
Данные добавляются через сервисы, поэтому действуют все обычные проверки.
Повторный запуск безопасен: уже существующие записи пропускаются.
"""
from datetime import datetime, timedelta

from src.ClubStat.constants import DATE_FORMAT
from src.ClubStat.database.init_db import ensure_db
from src.ClubStat.repositories import user_repository
from src.ClubStat.services import (
    auth_service, coach_service, reservation_service, workout_service,
)
from src.ClubStat.services.errors import ServiceError


def _try(action, *args) -> None:
    try:
        action(*args)
    except ServiceError as e:
        print(f"  пропущено: {e}")


def main() -> None:
    ensure_db()
    admin = user_repository.get_by_login("admin")
    if admin is None:
        print("Администратор admin не найден, демо-данные не добавлены.")
        return

    print("Тренеры...")
    _try(coach_service.create_coach, "Иван", "Петров", "Сергеевич")
    _try(coach_service.create_coach, "Мария", "Сидорова", None)
    _try(coach_service.create_coach, "Олег", "Смирнов", None)
    coaches = {c.surname: c.coach_id for c in coach_service.get_all_coaches()}

    print("Занятия...")
    _try(workout_service.create_workout, "Йога", "Занятие по йоге для начинающих",
         [coaches["Петров"]])
    _try(workout_service.create_workout, "Кроссфит",
         "Высокоинтенсивная функциональная тренировка",
         [coaches["Сидорова"], coaches["Смирнов"]])
    _try(workout_service.create_workout, "Пилатес", "Мягкая работа с мышцами корпуса",
         [coaches["Петров"], coaches["Сидорова"]])
    workouts = {w.name: w.workout_id for w in workout_service.get_all_workouts()}

    print("Посетители...")
    _try(auth_service.register_visitor, "Михаил", "Иванов", "Сергеевич", "misha2008", "legend1")
    _try(auth_service.register_visitor, "Анна", "Кузнецова", None, "anna_k", "secret1")
    misha = user_repository.get_by_login("misha2008")
    anna = user_repository.get_by_login("anna_k")

    print("Бронирования...")
    base = (datetime.now() + timedelta(days=2)).replace(hour=18, minute=0, second=0, microsecond=0)

    def slot(days: int, hour: int) -> str:
        return (base + timedelta(days=days)).replace(hour=hour).strftime(DATE_FORMAT)

    _try(reservation_service.create_reservation, misha.user_id, workouts["Йога"], slot(0, 18))
    _try(reservation_service.create_reservation, misha.user_id, workouts["Кроссфит"], slot(1, 19))
    _try(reservation_service.create_reservation, anna.user_id, workouts["Кроссфит"], slot(1, 19))
    _try(reservation_service.create_reservation, anna.user_id, workouts["Пилатес"], slot(2, 10))

    # разные статусы: одно бронирование завершаем, одно отменяет администратор
    all_reservations = reservation_service.get_all_reservations(admin)
    active = [r for r in all_reservations if r.status_name == "Активна"]
    if len(active) >= 4:
        _try(reservation_service.complete_reservation, admin, active[-1].reservation_id)
        _try(reservation_service.cancel_reservation, admin, active[-2].reservation_id)

    print("Готово. Логины: misha2008 / legend1, anna_k / secret1")


if __name__ == "__main__":
    main()
