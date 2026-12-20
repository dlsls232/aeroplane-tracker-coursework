"""Сбор данных о странах и самолётах из открытых API."""

from . import database
from .api import AeroplaneAPI
from .exceptions import AeroplaneTrackerError

MONITORED_COUNTRIES = (
    "Germany",
    "France",
    "Poland",
    "Austria",
    "Italy",
    "Spain",
    "Netherlands",
    "Belgium",
    "Switzerland",
    "Czechia",
)


def collect_data(
    countries: tuple[str, ...] = MONITORED_COUNTRIES,
    api: AeroplaneAPI | None = None,
) -> list[dict[str, int | str]]:
    """Загружает координаты стран и текущие самолёты в PostgreSQL.

    Ошибка одной страны не останавливает сбор по остальным странам.
    """
    database.create_tables()
    client = api or AeroplaneAPI()
    results: list[dict[str, int | str]] = []

    for country in countries:
        try:
            bounds = client.get_country_bounds(country)
            country_id = database.save_country(country, bounds)
            payload = client.get_aircraft_states(bounds)
            saved_count = database.save_aircraft(payload["states"], country_id)
            results.append({
                "country": country,
                "saved": saved_count,
                "status": "ok",
            })
            print(f"{country}: сохранено самолётов — {saved_count}")
        except (AeroplaneTrackerError, KeyError, TypeError, ValueError) as error:
            results.append({
                "country": country,
                "saved": 0,
                "status": "error",
            })
            print(f"{country}: не удалось получить данные — {error}")

    return results
