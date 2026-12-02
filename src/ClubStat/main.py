"""Точка входа. Запуск из корня проекта:  python -m src.ClubStat.main"""
from src.ClubStat import auth
from src.ClubStat.constants import ROLE_ADMIN_ID
from src.ClubStat.database.init_db import ensure_db
from src.ClubStat.menu import admin_menu, visitor_menu


def main() -> None:
    ensure_db()
    try:
        while True:
            print("\n===== ClubStat: учёт посещений клуба =====")
            print("1. Вход")
            print("2. Регистрация посетителя")
            print("0. Выход")
            choice = input("Выберите действие: ").strip()

            if choice == "1":
                user = auth.login()
                if user is None:
                    continue
                if user.user_role == ROLE_ADMIN_ID:
                    admin_menu(user)
                else:
                    visitor_menu(user)
            elif choice == "2":
                auth.register_visitor()
            elif choice == "0":
                break
            else:
                print("Неизвестная команда")
    except (KeyboardInterrupt, EOFError):
        print()
    print("До свидания!")


if __name__ == "__main__":
    main()
