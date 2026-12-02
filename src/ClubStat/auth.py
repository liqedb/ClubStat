"""Авторизация и регистрация: ввод данных в консоли и вызов сервисов."""
from getpass import getpass

from src.ClubStat.console import safe
from src.ClubStat.models.users import User
from src.ClubStat.services import auth_service


def login() -> User | None:
    login_value = input("Логин: ")
    password_value = getpass("Пароль: ")

    user = auth_service.authenticate(login_value, password_value)
    if not user:
        print("Неверный логин или пароль")
        return None
    return user


def _input_registration_data() -> tuple:
    name = input("Имя: ")
    surname = input("Фамилия: ")
    patronymic = input("Отчество (необязательно): ")
    login_value = input("Логин: ")
    password_value = getpass("Пароль: ")
    return name, surname, patronymic, login_value, password_value


@safe
def register_visitor() -> None:
    print("\n--- Регистрация посетителя ---")
    auth_service.register_visitor(*_input_registration_data())
    print("Регистрация прошла успешно. Теперь можно войти в систему.")


@safe
def add_admin(actor: User) -> None:
    print("\n--- Добавление администратора ---")
    auth_service.create_admin(actor, *_input_registration_data())
    print("Администратор добавлен.")


@safe
def change_password(user: User) -> None:
    print("\n--- Смена пароля ---")
    old_password = getpass("Текущий пароль: ")
    new_password = getpass("Новый пароль: ")
    auth_service.change_password(user, old_password, new_password)
    print("Пароль изменён.")
