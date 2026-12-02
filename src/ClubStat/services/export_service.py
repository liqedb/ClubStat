"""Выгрузка данных в JSON, CSV, XML и YAML (лабораторная работа №5)."""
from dataclasses import dataclass
from pathlib import Path

from src.ClubStat.constants import ROLE_ADMIN_ID
from src.ClubStat.models.users import User
from src.ClubStat.repositories import export_repository
from src.ClubStat.repositories.export_repository import RESERVATION_EXPORT, ExportSpec
from src.ClubStat.services import serializers
from src.ClubStat.services.errors import ServiceError

# Папка out лежит в корне проекта (рядом с папкой src)
DEFAULT_OUT_DIR = Path(__file__).resolve().parents[3] / "out"

_NEST_SEP = "__"


@dataclass
class ExportResult:
    files: list[Path]
    records_count: int


# ------------------------------------------------------------ сборка вложенных записей

def _collapse(node):
    """Объект, у которого все поля пустые (результат LEFT JOIN без пары), становится null."""
    if isinstance(node, dict):
        collapsed = {k: _collapse(v) for k, v in node.items()}
        if all(v is None for v in collapsed.values()):
            return None
        return collapsed
    return node


def nest(flat: dict) -> dict:
    """Строит вложенную запись из плоской строки: visitor__name -> {"visitor": {"name": ...}}."""
    result: dict = {}
    for key, value in flat.items():
        *parents, last = key.split(_NEST_SEP)
        node = result
        for part in parents:
            node = node.setdefault(part, {})
        node[last] = value
    # верхний уровень (сама запись) не схлопываем, только вложенные объекты
    return {k: _collapse(v) for k, v in result.items()}


def _get_path(record: dict, path: str):
    node = record
    for part in path.split("."):
        if not isinstance(node, dict):
            return None
        node = node.get(part)
    return node


def _set_path(record: dict, path: str, value) -> None:
    *parents, last = path.split(".")
    node = record
    for part in parents:
        node = node.get(part)
        if not isinstance(node, dict):
            return  # родителя нет (например, пустая связь) - списку некуда вставляться
    node[last] = value


def build_records(spec: ExportSpec) -> tuple[list[str], list[dict]]:
    """Возвращает (столбцы главного запроса, готовые вложенные записи)."""
    columns, flat_rows = export_repository.fetch(spec.query)
    records = []
    for flat in flat_rows:
        record = nest(flat)
        for collection in spec.collections:
            param = _get_path(record, collection.param_path)
            _, items = export_repository.fetch(collection.query, (param,))
            _set_path(record, collection.path, [nest(item) for item in items])
        records.append(record)
    return columns, records


# ------------------------------------------------------------ запись файлов

def write_export(spec: ExportSpec = RESERVATION_EXPORT, out_dir: Path | str | None = None) -> ExportResult:
    """Создаёт папку out (если её нет) и записывает data.json, data.csv, data.xml, data.yaml."""
    out_path = Path(out_dir) if out_dir else DEFAULT_OUT_DIR
    columns, records = build_records(spec)

    # сначала формируем все тексты, чтобы при ошибке не осталось наполовину записанных файлов
    contents = {
        "data.json": (serializers.to_json(records), "utf-8"),
        # utf-8-sig: Excel на Windows и Mac корректно открывает кириллицу
        "data.csv": (serializers.to_csv(records, empty_columns=columns), "utf-8-sig"),
        "data.xml": (serializers.to_xml(records, spec.root, spec.item), "utf-8"),
        "data.yaml": (serializers.to_yaml(records), "utf-8"),
    }

    try:
        out_path.mkdir(parents=True, exist_ok=True)
        files = []
        for name, (text, encoding) in contents.items():
            target = out_path / name
            with open(target, "w", encoding=encoding, newline="") as f:
                f.write(text)
            files.append(target)
    except OSError as e:
        raise ServiceError(f"Не удалось записать файлы выгрузки: {e}")

    return ExportResult(files=files, records_count=len(records))


def export_data(actor: User, spec: ExportSpec = RESERVATION_EXPORT,
                out_dir: Path | str | None = None) -> ExportResult:
    """Выгрузка из интерфейса: в данных есть ФИО и логины, поэтому нужны права администратора."""
    if actor is None or actor.user_role != ROLE_ADMIN_ID:
        raise ServiceError("Выгружать данные может только администратор")
    return write_export(spec, out_dir)
