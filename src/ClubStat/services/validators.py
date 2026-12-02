"""Общие проверки введённых данных."""
import re

from src.ClubStat.services.errors import ServiceError

_NAME_RE = re.compile(r"^[A-Za-zА-Яа-яЁё\- ]+$")
_LOGIN_RE = re.compile(r"^[A-Za-z0-9_.]{3,30}$")
MIN_PASSWORD_LENGTH = 6


def clean_person_part(value: str | None, field: str, required: bool) -> str | None:
    """Обрезает пробелы и проверяет часть ФИО. Для необязательного пустого поля возвращает None."""
    value = (value or "").strip()
    if not value:
        if required:
            raise ServiceError(f"{field} не может быть пустым")
        return None
    if len(value) > 50 or not _NAME_RE.match(value):
        raise ServiceError(f"{field}: допустимы только буквы, пробел и дефис (до 50 символов)")
    return value


def clean_login(value: str | None) -> str:
    value = (value or "").strip().lower()
    if not _LOGIN_RE.match(value):
        raise ServiceError(
            "Логин: 3-30 символов, только латинские буквы, цифры, '_' и '.'"
        )
    return value


def check_password(value: str | None) -> str:
    value = value or ""
    if len(value) < MIN_PASSWORD_LENGTH:
        raise ServiceError(f"Пароль должен содержать не менее {MIN_PASSWORD_LENGTH} символов")
    return value
