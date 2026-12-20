"""Класс DBManager для получения данных из PostgreSQL."""

from typing import Any

from psycopg2.extras import RealDictCursor

from . import database


class DBManager:
    """Выполняет выборки из таблиц countries и aircraft."""

    def get_countries_and_aeroplanes_count(self) -> list[dict[str, Any]]:
        """Возвращает список стран и количество самолётов в каждой области."""
        query = """
            SELECT c.name AS country,
                   COUNT(a.id) AS aeroplanes_count
            FROM countries AS c
            LEFT JOIN aircraft AS a ON a.country_id = c.id
            GROUP BY c.id, c.name
            ORDER BY c.name;
        """
        return self._fetch_all(query)

    def get_all_aeroplanes(self) -> list[dict[str, Any]]:
        """Возвращает все воздушные суда со всеми полями OpenSky."""
        query = """
            SELECT a.icao24, a.callsign, a.origin_country, a.time_position,
                   a.last_contact, a.longitude, a.latitude, a.baro_altitude,
                   a.on_ground, a.velocity, a.true_track, a.vertical_rate,
                   a.geo_altitude, a.squawk, a.spi, a.position_source,
                   c.name AS monitored_country, a.fetched_at
            FROM aircraft AS a
            LEFT JOIN countries AS c ON c.id = a.country_id
            ORDER BY a.icao24;
        """
        return self._fetch_all(query)

    def get_avg_speed(self) -> float | None:
        """Возвращает среднюю скорость самолётов в метрах в секунду."""
        query = "SELECT AVG(velocity) AS average_speed FROM aircraft;"
        result = self._fetch_one(query)
        return result["average_speed"] if result else None

    def get_aeroplanes_with_higher_speed(self) -> list[dict[str, Any]]:
        """Возвращает самолёты со скоростью выше средней по таблице."""
        query = """
            SELECT *
            FROM aircraft
            WHERE velocity > (SELECT AVG(velocity) FROM aircraft)
            ORDER BY velocity DESC;
        """
        return self._fetch_all(query)

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[dict[str, Any]]:
        """Ищет самолёты, позывной которых содержит переданные символы."""
        if not isinstance(keyword, str) or not keyword.strip():
            raise ValueError("Ключевое слово не должно быть пустым")
        query = """
            SELECT *
            FROM aircraft
            WHERE callsign ILIKE %s
            ORDER BY callsign;
        """
        return self._fetch_all(query, (f"%{keyword.strip()}%",))

    @staticmethod
    def _fetch_all(query: str, params: tuple | None = None) -> list[dict[str, Any]]:
        """Выполняет SELECT и возвращает все строки в виде словарей."""
        with database.get_connection() as connection:
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def _fetch_one(query: str, params: tuple | None = None) -> dict[str, Any] | None:
        """Выполняет SELECT и возвращает одну строку в виде словаря."""
        with database.get_connection() as connection:
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                row = cursor.fetchone()
                return dict(row) if row else None
