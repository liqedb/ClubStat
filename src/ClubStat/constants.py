"""Константы предметной области (значения совпадают со справочниками в schema.sql)."""

# Роли пользователей (таблица user_roles)
ROLE_ADMIN_ID = 1
ROLE_VISITOR_ID = 2

# Статусы бронирования (таблица reservation_status)
STATUS_ACTIVE = 1
STATUS_COMPLETED = 2
STATUS_CANCELLED = 3

# Бизнес-правило: сколько посетителей могут записаться на одно занятие в одно время
MAX_PARTICIPANTS = 10

# Формат даты и времени бронирования
DATE_FORMAT = "%Y-%m-%d %H:%M"
