from dataclasses import dataclass


@dataclass
class User:
    user_id: int
    name: str
    surname: str
    patronymic: str | None
    login: str
    password: str  # хранится хеш, а не открытый пароль
    user_role: int

    @property
    def full_name(self) -> str:
        """Служебное поле: ФИО одной строкой (в БД не хранится)."""
        return " ".join(p for p in (self.surname, self.name, self.patronymic) if p)
