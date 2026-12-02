"""Сериализация списка записей (словарей со вложенными словарями и списками)
в форматы JSON, CSV, XML и YAML. Функции универсальны: структура данных заранее
не известна, форматы строятся рекурсивным обходом.

Все функции возвращают готовый текст (str).
"""
import csv
import io
import json
import re
import xml.etree.ElementTree as ET


# ------------------------------------------------------------------ JSON

def to_json(records: list[dict]) -> str:
    return json.dumps(records, ensure_ascii=False, indent=2) + "\n"


# ------------------------------------------------------------------ CSV

def _flatten(value, prefix: str, out: dict) -> None:
    """Раскладывает вложенную запись в плоскую: ключи склеиваются через '_'.

    Вложенный объект даёт отдельные столбцы (visitor_name), а список объектов
    объединяется в одну ячейку по каждому полю через ';' (workout_coaches_name).
    """
    if isinstance(value, dict):
        for key, item in value.items():
            _flatten(item, f"{prefix}_{key}" if prefix else key, out)
    elif isinstance(value, list):
        if value and all(isinstance(i, dict) for i in value):
            keys = list(dict.fromkeys(k for i in value for k in i))
            for key in keys:
                parts = ["" if i.get(key) is None else str(i.get(key)) for i in value]
                # если все значения пустые, ячейка остаётся пустой (а не ';;')
                out[f"{prefix}_{key}"] = ";".join(parts) if any(parts) else ""
        else:
            out[prefix] = ";".join("" if i is None else str(i) for i in value)
    else:
        out[prefix] = "" if value is None else value


def to_csv(records: list[dict], empty_columns: list[str] | None = None) -> str:
    """empty_columns - заголовок на случай, когда записей нет."""
    flat_rows = []
    for record in records:
        flat: dict = {}
        _flatten(record, "", flat)
        flat_rows.append(flat)

    # заголовок - объединение всех ключей (у разных записей список может быть разной длины)
    header = list(dict.fromkeys(k for row in flat_rows for k in row))
    # пустой вложенный объект (null) даёт столбец с именем объекта; он лишний, если у других
    # записей тот же объект раскрыт в столбцы admin_login, admin_name и т.д.
    header = [
        h for h in header
        if not (any(o.startswith(h + "_") for o in header)
                and all(row.get(h, "") == "" for row in flat_rows))
    ]
    if not header:
        header = [c.replace("__", "_") for c in (empty_columns or [])]

    buffer = io.StringIO()
    writer = csv.DictWriter(
        buffer, fieldnames=header, lineterminator="\n", restval="", extrasaction="ignore"
    )
    writer.writeheader()
    writer.writerows(flat_rows)
    return buffer.getvalue()


# ------------------------------------------------------------------ XML

def _item_name(list_name: str) -> str:
    """Имя элемента списка по имени списка: coaches -> coach, skills -> skill."""
    if list_name.endswith("ies") and len(list_name) > 3:
        return list_name[:-3] + "y"
    if re.search(r"(ch|sh|ss|x)es$", list_name):
        return list_name[:-2]
    if list_name.endswith("s") and len(list_name) > 1:
        return list_name[:-1]
    return "item"


def _xml_text(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _append_xml(parent: ET.Element, name: str, value) -> None:
    element = ET.SubElement(parent, name)
    if isinstance(value, dict):
        for key, item in value.items():
            _append_xml(element, key, item)
    elif isinstance(value, list):
        child_name = _item_name(name)
        for item in value:
            _append_xml(element, child_name, item)
    elif value is not None:
        element.text = _xml_text(value)  # None -> пустой элемент


def to_xml(records: list[dict], root_name: str, item_name: str) -> str:
    root = ET.Element(root_name)
    for record in records:
        _append_xml(root, item_name, record)
    ET.indent(root, space="    ")
    body = ET.tostring(root, encoding="unicode")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + body + "\n"


# ------------------------------------------------------------------ YAML

# Обычная (без кавычек) строка: начинается с буквы, дальше буквы, цифры, пробел, _ . -
_PLAIN_YAML = re.compile(r"^[A-Za-zА-Яа-яЁё][A-Za-zА-Яа-яЁё0-9 _.\-]*$")
_YAML_RESERVED = {"true", "false", "null", "yes", "no", "on", "off", "y", "n"}


def _yaml_scalar(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value)
    if _PLAIN_YAML.match(text) and text == text.strip() and text.lower() not in _YAML_RESERVED:
        return text
    # Строка в двойных кавычках в стиле JSON - корректный скаляр YAML
    # (экранирует кавычки, переводы строк, двоеточия, даты и т.п.)
    return json.dumps(text, ensure_ascii=False)


def _yaml_empty(value) -> str:
    return "{}" if isinstance(value, dict) else "[]"


def _yaml_lines(value, indent: int) -> list[str]:
    pad = "  " * indent
    lines: list[str] = []

    if isinstance(value, dict):
        for key, item in value.items():
            name = _yaml_scalar(str(key))
            if isinstance(item, (dict, list)):
                if item:
                    lines.append(f"{pad}{name}:")
                    lines.extend(_yaml_lines(item, indent + 1))
                else:
                    lines.append(f"{pad}{name}: {_yaml_empty(item)}")
            else:
                lines.append(f"{pad}{name}: {_yaml_scalar(item)}")

    elif isinstance(value, list):
        for item in value:
            if isinstance(item, dict) and item:
                inner = _yaml_lines(item, indent + 1)
                # первая строка вложенного объекта начинается с дефиса списка
                inner[0] = f"{pad}- " + inner[0][len(pad) + 2:]
                lines.extend(inner)
            elif isinstance(item, list) and item:
                lines.append(f"{pad}-")
                lines.extend(_yaml_lines(item, indent + 1))
            elif isinstance(item, (dict, list)):
                lines.append(f"{pad}- {_yaml_empty(item)}")
            else:
                lines.append(f"{pad}- {_yaml_scalar(item)}")
    return lines


def to_yaml(records: list[dict]) -> str:
    if not records:
        return "[]\n"
    return "\n".join(_yaml_lines(records, 0)) + "\n"
