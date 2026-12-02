"""Авторизация и регистрация пользователей."""
from src.ClubStat.constants import ROLE_ADMIN_ID, ROLE_VISITOR_ID
from src.ClubStat.models.users import User
from src.ClubStat.repositories import user_repository
from src.ClubStat.security import hash_password, verify_password
from src.ClubStat.services.errors import ServiceError
from src.ClubStat.services.validators import check_password, clean_login, clean_person_part


def authenticate(login: str, password: str) -> User | None:
    """Возвращает пользователя, если логин и пароль верны, иначе None."""
    user = user_repository.get_by_login((login or "").strip().lower())
    if user and verify_password(password or "", user.password):
        return user
    return None


def _register(name, surname, patronymic, login, password, role_id: int) -> None:
    name = clean_person_part(name, "Имя", required=True)
    surname = clean_person_part(surname, "Фамилия", required=True)
    patronymic = clean_person_part(patronymic, "Отчество", required=False)
    login = clean_login(login)
    password = check_password(password)

    if user_repository.get_by_login(login):
        raise ServiceError("Пользователь с таким логином уже существует")

    user_repository.create(name, surname, patronymic, login, hash_password(password), role_id)


def register_visitor(name: str, surname: str, patronymic: str | None,
                     login: str, password: str) -> None:
    _register(name, surname, patronymic, login, password, ROLE_VISITOR_ID)


def create_admin(actor: User, name: str, surname: str, patronymic: str | None,
                 login: str, password: str) -> None:
    """Добавить администратора может только администратор."""
    if actor is None or actor.user_role != ROLE_ADMIN_ID:
        raise ServiceError("Только администратор может добавлять администраторов")
    _register(name, surname, patronymic, login, password, ROLE_ADMIN_ID)


def change_password(user: User, old_password: str, new_password: str) -> None:
    current = user_repository.get_by_id(user.user_id)
    if not current or not verify_password(old_password or "", current.password):
        raise ServiceError("Текущий пароль указан неверно")
    new_password = check_password(new_password)
    user_repository.update_password(user.user_id, hash_password(new_password))
