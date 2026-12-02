from dataclasses import dataclass


@dataclass
class Coach:
    coach_id: int
    name: str
    surname: str
    patronymic: str | None = None

    @property
    def full_name(self) -> str:
        """Служебное поле: ФИО одной строкой (в БД не хранится)."""
        return " ".join(p for p in (self.surname, self.name, self.patronymic) if p)
