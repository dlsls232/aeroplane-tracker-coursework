"""Операции над коллекциями воздушных судов."""

from math import isfinite

from .models import Aeroplane


def top_by_altitude(aeroplanes: list[Aeroplane], limit: int) -> list[Aeroplane]:
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("Количество N должно быть положительным целым числом")
    return sorted(
        (plane for plane in aeroplanes if plane.altitude is not None),
        key=lambda plane: plane.altitude,
        reverse=True,
    )[:limit]


def filter_by_registration_country(aeroplanes: list[Aeroplane], country: str) -> list[Aeroplane]:
    if not isinstance(country, str) or not country.strip():
        raise ValueError("Название страны регистрации не должно быть пустым")
    normalized = country.casefold().strip()
    return [plane for plane in aeroplanes if plane.origin_country.casefold() == normalized]


def filter_by_altitude(
    aeroplanes: list[Aeroplane], minimum: float, maximum: float
) -> list[Aeroplane]:
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value)
           for value in (minimum, maximum)):
        raise ValueError("Границы высоты должны быть конечными числами")
    if minimum < 0 or maximum < minimum:
        raise ValueError("Некорректный диапазон высот")
    return [plane for plane in aeroplanes
            if plane.altitude is not None and minimum <= plane.altitude <= maximum]


def format_aeroplane(plane: Aeroplane) -> str:
    altitude = f"{plane.altitude:.0f} м" if plane.altitude is not None else "нет данных"
    speed = f"{plane.velocity:.1f} м/с" if plane.velocity is not None else "нет данных"
    status = "на земле" if plane.on_ground else "в воздухе"
    return (f"{plane.icao24.upper():8} | {plane.callsign or 'без позывного':10} | "
            f"{plane.origin_country:20} | высота: {altitude:12} | скорость: {speed:12} | {status}")
