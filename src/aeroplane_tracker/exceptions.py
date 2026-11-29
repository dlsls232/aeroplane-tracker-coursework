"""Исключения приложения Aeroplane Tracker."""


class AeroplaneTrackerError(Exception):
    """Базовое исключение приложения."""


class APIError(AeroplaneTrackerError):
    """Ошибка взаимодействия с внешним API или его ответа."""


class CountryNotFoundError(AeroplaneTrackerError):
    """Страна не найдена в геокодере."""


class StorageError(AeroplaneTrackerError):
    """Ошибка чтения, проверки или записи хранилища."""


class ValidationError(AeroplaneTrackerError, ValueError):
    """Некорректные данные модели."""
