"""Абстрактные контракты для API-клиентов и хранилищ."""

from abc import ABC, abstractmethod
from typing import Any


class BaseAPI(ABC):
    """Общий контракт API-клиента."""

    @abstractmethod
    def get_country_bounds(self, country: str) -> tuple[float, float, float, float]:
        """Вернуть south, north, west, east для страны."""

    @abstractmethod
    def get_aircraft_states(self, bounds: tuple[float, float, float, float]) -> dict[str, Any]:
        """Вернуть исходный ответ OpenSky со списком states и временем снимка."""


class BaseSaver(ABC):
    """Общий контракт хранилища воздушных судов."""

    @abstractmethod
    def add_aeroplane(self, aeroplane: Any) -> None:
        """Добавить или обновить одно воздушное судно."""

    @abstractmethod
    def get_aeroplanes(self, **criteria: Any) -> list[Any]:
        """Получить воздушные суда с необязательной фильтрацией."""

    @abstractmethod
    def delete_aeroplane(self, icao24: str) -> bool:
        """Удалить воздушное судно по уникальному ICAO24."""
