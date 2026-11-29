"""JSON-хранилище воздушных судов."""

import json
from pathlib import Path
from typing import Any

from .abstract import BaseSaver
from .exceptions import StorageError, ValidationError
from .models import Aeroplane


class JSONSaver(BaseSaver):
    """Хранит записи Aeroplane; ICAO24 является уникальным ключом."""

    def __init__(self, file_path: str | Path = "data/aeroplanes.json") -> None:
        self.file_path = Path(file_path)

    def _read(self) -> list[dict[str, Any]]:
        if not self.file_path.exists():
            return []
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise StorageError(f"Не удалось прочитать JSON: {exc}") from exc
        if not isinstance(data, list):
            raise StorageError("Корневой элемент JSON должен быть списком")
        for index, record in enumerate(data):
            try:
                Aeroplane.from_dict(record)
            except (ValidationError, TypeError, ValueError) as exc:
                raise StorageError(f"Некорректная запись JSON под номером {index + 1}: {exc}") from exc
        return data

    def _write(self, records: list[dict[str, Any]]) -> None:
        temporary = self.file_path.with_name(self.file_path.name + ".tmp")
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            with temporary.open("w", encoding="utf-8") as file:
                json.dump(records, file, ensure_ascii=False, indent=4, allow_nan=False)
                file.write("\n")
            temporary.replace(self.file_path)
        except (OSError, TypeError, ValueError) as exc:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
            raise StorageError(f"Не удалось записать JSON: {exc}") from exc

    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        self.add_many([aeroplane])

    def add_many(self, aeroplanes: list[Aeroplane]) -> int:
        if not isinstance(aeroplanes, list):
            raise TypeError("Ожидается список объектов Aeroplane")
        if any(not isinstance(plane, Aeroplane) for plane in aeroplanes):
            raise TypeError("Все элементы должны быть объектами Aeroplane")
        records_by_icao = {record["icao24"].lower(): record for record in self._read()}
        for plane in aeroplanes:
            records_by_icao[plane.icao24] = plane.to_dict()
        self._write(list(records_by_icao.values()))
        return len(aeroplanes)

    def get_aeroplanes(self, **criteria: Any) -> list[Aeroplane]:
        allowed = set(Aeroplane.__dataclass_fields__)
        unknown = set(criteria) - allowed
        if unknown:
            raise ValueError(f"Неизвестные критерии фильтрации: {', '.join(sorted(unknown))}")
        result: list[Aeroplane] = []
        for record in self._read():
            plane = Aeroplane.from_dict(record)
            if all(getattr(plane, key) == value for key, value in criteria.items()):
                result.append(plane)
        return result

    def delete_aeroplane(self, icao24: str) -> bool:
        if not isinstance(icao24, str) or not icao24.strip():
            raise ValueError("ICAO24 не должен быть пустым")
        target = icao24.strip().lower()
        records = self._read()
        filtered = [item for item in records if item["icao24"].lower() != target]
        if len(filtered) == len(records):
            return False
        self._write(filtered)
        return True

    def clear(self) -> None:
        self._write([])
