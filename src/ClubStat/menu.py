"""Консольные меню приложения. Работают только через сервисный слой."""
from src.ClubStat import auth
from src.ClubStat.console import input_int, print_table, safe
from src.ClubStat.constants import MAX_PARTICIPANTS
from src.ClubStat.models.users import User
from src.ClubStat.services import (
    coach_service, export_service, reservation_service, workout_service,
)


# ---------------------------------------------------------------- вывод данных

def show_workouts() -> None:
    workouts = workout_service.get_all_workouts()
    print("\n--- Занятия ---")
    print_table(
        ["№", "Название", "Описание", "Тренеры"],
        [[w.workout_id, w.name, w.description, w.coach_names] for w in workouts],
    )


def show_coaches() -> None:
    coaches = coach_service.get_all_coaches()
    print("\n--- Тренеры ---")
    print_table(["№", "ФИО"], [[c.coach_id, c.full_name] for c in coaches])


def show_reservations(reservations, with_visitor: bool) -> None:
    if with_visitor:
        headers = ["№", "Посетитель", "Занятие", "Дата и время", "Статус", "Админ №"]
        rows = [
            [r.reservation_id, r.visitor_full_name, r.workout_name,
             r.reservation_date, r.status_name, r.admin_id]
            for r in reservations
        ]
    else:
        headers = ["№", "Занятие", "Дата и время", "Статус"]
        rows = [
            [r.reservation_id, r.workout_name, r.reservation_date, r.status_name]
            for r in reservations
        ]
    print_table(headers, rows)


def _input_coach_ids() -> list[int]:
    """Показывает тренеров и просит выбрать номера через запятую."""
    show_coaches()
    raw = input("Номера тренеров через запятую: ")
    ids = []
    for part in raw.split(","):
        part = part.strip()
        if not part.isdigit():
            print("Ошибка: номера тренеров должны быть числами")
            return []
        ids.append(int(part))
    return ids


# ---------------------------------------------------------------- администратор: занятия

@safe
def _add_workout() -> None:
    name = input("Название занятия: ")
    description = input("Описание: ")
    coach_ids = _input_coach_ids()
    workout_service.create_workout(name, description, coach_ids)
    print("Занятие добавлено.")


@safe
def _edit_workout() -> None:
    show_workouts()
    workout_id = input_int("Номер занятия для изменения: ")
    if workout_id is None:
        return
    current = workout_service.get_workout(workout_id)
    name = input(f"Название [{current.name}]: ").strip() or current.name
    description = input(f"Описание [{current.description}]: ").strip() or current.description
    change = input("Изменить тренеров? (да/нет): ").strip().lower()
    coach_ids = _input_coach_ids() if change in ("да", "д", "y", "yes") else None
    workout_service.update_workout(workout_id, name, description, coach_ids)
    print("Занятие обновлено.")


@safe
def _delete_workout() -> None:
    show_workouts()
    workout_id = input_int("Номер занятия для удаления: ")
    if workout_id is None:
        return
    workout_service.delete_workout(workout_id)
    print("Занятие удалено.")


def workouts_menu() -> None:
    while True:
        print("\n===== Меню занятий =====")
        print("1. Просмотр занятий")
        print("2. Добавить занятие")
        print("3. Изменить занятие")
        print("4. Удалить занятие")
        print("0. Назад")
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            safe(show_workouts)()
        elif choice == "2":
            _add_workout()
        elif choice == "3":
            _edit_workout()
        elif choice == "4":
            _delete_workout()
        elif choice == "0":
            break
        else:
            print("Неизвестная команда")


# ---------------------------------------------------------------- администратор: тренеры

@safe
def _add_coach() -> None:
    name = input("Имя: ")
    surname = input("Фамилия: ")
    patronymic = input("Отчество (необязательно): ")
    coach_service.create_coach(name, surname, patronymic)
    print("Тренер добавлен.")


@safe
def _edit_coach() -> None:
    show_coaches()
    coach_id = input_int("Номер тренера для изменения: ")
    if coach_id is None:
        return
    current = coach_service.get_coach(coach_id)
    name = input(f"Имя [{current.name}]: ").strip() or current.name
    surname = input(f"Фамилия [{current.surname}]: ").strip() or current.surname
    patronymic = input(f"Отчество [{current.patronymic or '-'}]: ").strip() or current.patronymic
    coach_service.update_coach(coach_id, name, surname, patronymic)
    print("Данные тренера обновлены.")


@safe
def _delete_coach() -> None:
    show_coaches()
    coach_id = input_int("Номер тренера для удаления: ")
    if coach_id is None:
        return
    coach_service.delete_coach(coach_id)
    print("Тренер удалён.")


def coaches_menu() -> None:
    while True:
        print("\n===== Меню тренеров =====")
        print("1. Просмотр тренеров")
        print("2. Добавить тренера")
        print("3. Изменить тренера")
        print("4. Удалить тренера")
        print("0. Назад")
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            safe(show_coaches)()
        elif choice == "2":
            _add_coach()
        elif choice == "3":
            _edit_coach()
        elif choice == "4":
            _delete_coach()
        elif choice == "0":
            break
        else:
            print("Неизвестная команда")


# ---------------------------------------------------------------- администратор: бронирования

@safe
def _show_all_reservations(admin: User) -> None:
    print("\n--- Все бронирования ---")
    show_reservations(reservation_service.get_all_reservations(admin), with_visitor=True)


@safe
def _cancel_any(admin: User) -> None:
    _show_all_reservations(admin)
    reservation_id = input_int("Номер бронирования для отмены: ")
    if reservation_id is None:
        return
    reservation_service.cancel_reservation(admin, reservation_id)
    print("Бронирование отменено.")


@safe
def _complete(admin: User) -> None:
    _show_all_reservations(admin)
    reservation_id = input_int("Номер бронирования, которое состоялось: ")
    if reservation_id is None:
        return
    reservation_service.complete_reservation(admin, reservation_id)
    print("Бронирование отмечено как завершённое.")


def reservations_menu(admin: User) -> None:
    while True:
        print("\n===== Меню бронирований =====")
        print("1. Просмотр всех бронирований")
        print("2. Отменить бронирование")
        print("3. Отметить посещение (завершить)")
        print("0. Назад")
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            _show_all_reservations(admin)
        elif choice == "2":
            _cancel_any(admin)
        elif choice == "3":
            _complete(admin)
        elif choice == "0":
            break
        else:
            print("Неизвестная команда")


@safe
def _export(admin: User) -> None:
    result = export_service.export_data(admin)
    print(f"Выгружено бронирований: {result.records_count}")
    print("Созданы файлы:")
    for path in result.files:
        print(f"  {path}")


def admin_menu(user: User) -> None:
    while True:
        print(f"\n===== Администратор ({user.login}) =====")
        print("1. Меню занятий")
        print("2. Меню тренеров")
        print("3. Меню бронирований")
        print("4. Добавить администратора")
        print("5. Сменить пароль")
        print("6. Экспорт данных (JSON, CSV, XML, YAML)")
        print("0. Выход")
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            workouts_menu()
        elif choice == "2":
            coaches_menu()
        elif choice == "3":
            reservations_menu(user)
        elif choice == "4":
            auth.add_admin(user)
        elif choice == "5":
            auth.change_password(user)
        elif choice == "6":
            _export(user)
        elif choice == "0":
            break
        else:
            print("Неизвестная команда")


# ---------------------------------------------------------------- посетитель

@safe
def _book(visitor: User) -> None:
    show_workouts()
    workout_id = input_int("Номер занятия: ")
    if workout_id is None:
        return
    date_text = input("Дата и время (ГГГГ-ММ-ДД ЧЧ:ММ): ")
    reservation_service.create_reservation(visitor.user_id, workout_id, date_text)
    print("Вы записаны на занятие.")


@safe
def _show_my(visitor: User) -> None:
    print("\n--- Мои бронирования ---")
    show_reservations(reservation_service.get_my_reservations(visitor.user_id), with_visitor=False)


@safe
def _cancel_mine(visitor: User) -> None:
    _show_my(visitor)
    reservation_id = input_int("Номер бронирования для отмены: ")
    if reservation_id is None:
        return
    reservation_service.cancel_reservation(visitor, reservation_id)
    print("Бронирование отменено.")


def visitor_menu(user: User) -> None:
    while True:
        print(f"\n===== Посетитель ({user.login}) =====")
        print("1. Расписание занятий")
        print("2. Записаться на занятие")
        print("3. Мои бронирования")
        print("4. Отменить бронирование")
        print("5. Сменить пароль")
        print("0. Выход")
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            safe(show_workouts)()
            print(f"(на одно занятие в одно время можно записать до {MAX_PARTICIPANTS} человек)")
        elif choice == "2":
            _book(user)
        elif choice == "3":
            _show_my(user)
        elif choice == "4":
            _cancel_mine(user)
        elif choice == "5":
            auth.change_password(user)
        elif choice == "0":
            break
        else:
            print("Неизвестная команда")
