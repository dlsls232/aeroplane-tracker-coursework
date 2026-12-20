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
