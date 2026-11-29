"""Модель воздушного судна и преобразование ответов OpenSky."""

from dataclasses import dataclass
from math import isfinite
from typing import Any

from .exceptions import ValidationError


@dataclass(frozen=True)
class Aeroplane:
    """Нормализованное воздушное судно. Высота — метры, скорость — м/с."""
    icao24: str
    callsign: str
    origin_country: str
    longitude: float | None
    latitude: float | None
    altitude: float | None
    velocity: float | None
    on_ground: bool

    def __post_init__(self) -> None:
        if not isinstance(self.icao24, str) or not self.icao24.strip():
            raise ValidationError("icao24 должен быть непустой строкой")
        object.__setattr__(self, "icao24", self.icao24.strip().lower())
        if not isinstance(self.callsign, str):
            raise ValidationError("callsign должен быть строкой")
        object.__setattr__(self, "callsign", self.callsign.strip())
        if not isinstance(self.origin_country, str) or not self.origin_country.strip():
            raise ValidationError("origin_country должен быть непустой строкой")
        object.__setattr__(self, "origin_country", self.origin_country.strip())
        for field_name in ("longitude", "latitude", "altitude", "velocity"):
            value = getattr(self, field_name)
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value)):
                raise ValidationError(f"{field_name} должен быть конечным числом или None")
        if self.longitude is not None and not -180 <= self.longitude <= 180:
            raise ValidationError("longitude должен находиться в диапазоне от -180 до 180")
        if self.latitude is not None and not -90 <= self.latitude <= 90:
            raise ValidationError("latitude должен находиться в диапазоне от -90 до 90")
        if self.altitude is not None and self.altitude < 0:
            raise ValidationError("altitude не может быть отрицательной")
        if self.velocity is not None and self.velocity < 0:
            raise ValidationError("velocity не может быть отрицательной")
        if not isinstance(self.on_ground, bool):
            raise ValidationError("on_ground должен иметь тип bool")

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self._comparable(self.altitude) < self._comparable(other.altitude)

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self._comparable(self.altitude) > self._comparable(other.altitude)

    @staticmethod
    def _comparable(value: float | None) -> float:
        return -1.0 if value is None else float(value)

    def faster_than(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            raise TypeError("Сравнивать можно только объекты Aeroplane")
        return self._comparable(self.velocity) > self._comparable(other.velocity)

    def to_dict(self) -> dict[str, Any]:
        return {"icao24": self.icao24, "callsign": self.callsign, "origin_country": self.origin_country,
                "longitude": self.longitude, "latitude": self.latitude, "altitude": self.altitude,
                "velocity": self.velocity, "on_ground": self.on_ground}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Aeroplane":
        if not isinstance(data, dict):
            raise ValidationError("Запись воздушного судна должна быть JSON-объектом")
        try:
            return cls(**data)
        except TypeError as exc:
            raise ValidationError(f"Некорректный набор полей воздушного судна: {exc}") from exc

    @classmethod
    def from_opensky_state(cls, state: list[Any] | tuple[Any, ...]) -> "Aeroplane":
        if not isinstance(state, (list, tuple)) or len(state) < 14:
            raise ValidationError("Некорректная запись states от OpenSky")
        if state[0] is None:
            raise ValidationError("В записи OpenSky отсутствует ICAO24")
        if state[2] is None or not str(state[2]).strip():
            raise ValidationError("В записи OpenSky отсутствует страна регистрации")
        if not isinstance(state[8], bool):
            raise ValidationError("Признак on_ground от OpenSky должен быть bool")
        try:
            return cls(icao24=str(state[0]), callsign="" if state[1] is None else str(state[1]),
                origin_country=str(state[2]), longitude=state[5], latitude=state[6],
                altitude=state[7] if state[7] is not None else state[13], velocity=state[9], on_ground=state[8])
        except (TypeError, ValueError) as exc:
            if isinstance(exc, ValidationError):
                raise
            raise ValidationError(f"Некорректные значения в записи OpenSky: {exc}") from exc

    @classmethod
    def cast_to_object_list(cls, states: list[list[Any]]) -> list["Aeroplane"]:
        if not isinstance(states, list):
            raise ValidationError("Список states должен быть списком")
        result: list[Aeroplane] = []
        for state in states:
            try:
                result.append(cls.from_opensky_state(state))
            except (ValidationError, TypeError, ValueError):
                continue
        return result
