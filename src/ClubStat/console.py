"""Вспомогательные функции консольного интерфейса (ввод и вывод)."""
import sqlite3
from functools import wraps

from src.ClubStat.services.errors import ServiceError


def safe(action):
    """Декоратор: показывает ошибки сервисов пользователю вместо падения программы."""
    @wraps(action)
    def wrapper(*args, **kwargs):
        try:
            return action(*args, **kwargs)
        except ServiceError as e:
            print(f"Ошибка: {e}")
        except sqlite3.Error as e:
            print(f"Ошибка базы данных: {e}")
    return wrapper


def input_int(prompt: str) -> int | None:
    """Читает целое число. При неверном вводе сообщает об этом и возвращает None."""
    value = input(prompt).strip()
    if not value.lstrip("-").isdigit():
        print("Ошибка: нужно ввести число")
        return None
    return int(value)


def print_table(headers: list[str], rows: list[list]) -> None:
    if not rows:
        print("(список пуст)")
        return
    table = [[str(c) if c is not None else "-" for c in row] for row in rows]
    widths = [max(len(h), *(len(r[i]) for r in table)) for i, h in enumerate(headers)]
    line = "  ".join(h.ljust(w) for h, w in zip(headers, widths))
    print(line)
    print("-" * len(line))
    for r in table:
        print("  ".join(c.ljust(w) for c, w in zip(r, widths)))
