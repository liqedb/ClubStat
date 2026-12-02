"""Бизнес-логика работы с занятиями."""
from src.ClubStat.models.workout import Workout
from src.ClubStat.repositories import (
    coach_repository, coach_workout_repository, reservation_repository, workout_repository,
)
from src.ClubStat.services.errors import ServiceError


def _clean_text(value: str | None, field: str, max_len: int) -> str:
    value = (value or "").strip()
    if not value:
        raise ServiceError(f"{field} не может быть пустым")
    if len(value) > max_len:
        raise ServiceError(f"{field} слишком длинное (максимум {max_len} символов)")
    return value


def _check_coaches(coach_ids: list[int]) -> list[int]:
    unique_ids = list(dict.fromkeys(coach_ids or []))
    if not unique_ids:
        raise ServiceError("Нужно выбрать хотя бы одного тренера")
    for coach_id in unique_ids:
        if not coach_repository.get_by_id(coach_id):
            raise ServiceError(f"Тренер с номером {coach_id} не найден")
    return unique_ids


def _check_description_unique(description: str, exclude_id: int | None = None) -> None:
    for w in workout_repository.get_all():
        if w.workout_id != exclude_id and w.description.lower() == description.lower():
            raise ServiceError("Занятие с таким описанием уже существует")


def _with_coaches(workout: Workout) -> Workout:
    """Заполняет служебное поле coach_names."""
    coaches = coach_workout_repository.get_coaches_by_workout(workout.workout_id)
    workout.coach_names = ", ".join(c.full_name for c in coaches) or "не назначен"
    return workout


def create_workout(name: str, description: str, coach_ids: list[int]) -> None:
    name = _clean_text(name, "Название", 100)
    description = _clean_text(description, "Описание", 300)
    coach_ids = _check_coaches(coach_ids)
    _check_description_unique(description)

    workout_id = workout_repository.create(name, description)
    for coach_id in coach_ids:
        coach_workout_repository.create(coach_id, workout_id)


def get_all_workouts() -> list[Workout]:
    return [_with_coaches(w) for w in workout_repository.get_all()]


def get_workout(workout_id: int) -> Workout:
    workout = workout_repository.get_by_id(workout_id)
    if not workout:
        raise ServiceError("Занятие не найдено")
    return _with_coaches(workout)


def update_workout(workout_id: int, name: str, description: str,
                   coach_ids: list[int] | None = None) -> None:
    """coach_ids=None - тренеров не менять."""
    get_workout(workout_id)
    name = _clean_text(name, "Название", 100)
    description = _clean_text(description, "Описание", 300)
    _check_description_unique(description, exclude_id=workout_id)
    if coach_ids is not None:
        coach_ids = _check_coaches(coach_ids)

    workout_repository.update(workout_id, name, description)
    if coach_ids is not None:
        coach_workout_repository.delete_by_workout(workout_id)
        for coach_id in coach_ids:
            coach_workout_repository.create(coach_id, workout_id)


def delete_workout(workout_id: int) -> None:
    get_workout(workout_id)
    if reservation_repository.count_by_workout(workout_id) > 0:
        raise ServiceError(
            "Нельзя удалить занятие: по нему есть бронирования (история сохраняется)"
        )
    coach_workout_repository.delete_by_workout(workout_id)
    workout_repository.delete(workout_id)
