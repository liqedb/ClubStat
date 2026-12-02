"""Бизнес-логика работы с тренерами."""
from src.ClubStat.models.coach import Coach
from src.ClubStat.repositories import coach_repository, coach_workout_repository
from src.ClubStat.services.errors import ServiceError
from src.ClubStat.services.validators import clean_person_part


def _same_person(c: Coach, name: str, surname: str, patronymic: str | None) -> bool:
    return (
        c.name.lower() == name.lower()
        and c.surname.lower() == surname.lower()
        and (c.patronymic or "").lower() == (patronymic or "").lower()
    )


def create_coach(name: str, surname: str, patronymic: str | None = None) -> None:
    # порядок проверок соответствует блок-схеме «Алгоритм создания тренера»
    name = clean_person_part(name, "Имя", required=True)
    surname = clean_person_part(surname, "Фамилия", required=True)
    patronymic = clean_person_part(patronymic, "Отчество", required=False)

    for c in coach_repository.get_all():
        if _same_person(c, name, surname, patronymic):
            raise ServiceError("Тренер уже существует")

    coach_repository.create(name, surname, patronymic)


def get_all_coaches() -> list[Coach]:
    return coach_repository.get_all()


def get_coach(coach_id: int) -> Coach:
    coach = coach_repository.get_by_id(coach_id)
    if not coach:
        raise ServiceError("Тренер не найден")
    return coach


def update_coach(coach_id: int, name: str, surname: str, patronymic: str | None = None) -> None:
    get_coach(coach_id)
    name = clean_person_part(name, "Имя", required=True)
    surname = clean_person_part(surname, "Фамилия", required=True)
    patronymic = clean_person_part(patronymic, "Отчество", required=False)

    for c in coach_repository.get_all():
        if c.coach_id != coach_id and _same_person(c, name, surname, patronymic):
            raise ServiceError("Тренер с такими данными уже существует")

    coach_repository.update(coach_id, name, surname, patronymic)


def delete_coach(coach_id: int) -> None:
    get_coach(coach_id)
    # сначала снимаем тренера со всех занятий (иначе внешний ключ не даст удалить запись)
    coach_workout_repository.delete_by_coach(coach_id)
    coach_repository.delete(coach_id)
