from dataclasses import dataclass


@dataclass
class Workout:
    workout_id: int
    name: str
    description: str
    # служебное поле: тренеры занятия текстом (в БД не хранится)
    coach_names: str | None = None
