"""Выгрузка данных из командной строки (лабораторная работа №5).

Запуск из корня проекта:  python3 -m src.ClubStat.export
Файлы data.json, data.csv, data.xml, data.yaml создаются в папке out.
"""
from src.ClubStat.database.init_db import ensure_db
from src.ClubStat.services import export_service
from src.ClubStat.services.errors import ServiceError


def main() -> None:
    ensure_db()
    try:
        result = export_service.write_export()
    except ServiceError as e:
        print(f"Ошибка: {e}")
        return
    print(f"Выгружено записей: {result.records_count}")
    for path in result.files:
        print(f"  {path}")


if __name__ == "__main__":
    main()
