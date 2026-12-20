"""Подключение к PostgreSQL и сохранение данных проекта."""

import os
from contextlib import contextmanager
from typing import Any, Iterator

import psycopg2
from dotenv import load_dotenv

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS countries (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    min_latitude DOUBLE PRECISION NOT NULL,
    max_latitude DOUBLE PRECISION NOT NULL,
    min_longitude DOUBLE PRECISION NOT NULL,
    max_longitude DOUBLE PRECISION NOT NULL,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS aircraft (
    id SERIAL PRIMARY KEY,
    icao24 VARCHAR(6) NOT NULL UNIQUE,
    callsign VARCHAR(20),
    origin_country VARCHAR(100),
    time_position BIGINT,
    last_contact BIGINT,
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    baro_altitude DOUBLE PRECISION,
    on_ground BOOLEAN NOT NULL DEFAULT FALSE,
    velocity DOUBLE PRECISION,
    true_track DOUBLE PRECISION,
    vertical_rate DOUBLE PRECISION,
    geo_altitude DOUBLE PRECISION,
    squawk VARCHAR(10),
    spi BOOLEAN,
    position_source INTEGER,
    country_id INTEGER REFERENCES countries(id) ON DELETE SET NULL,
    fetched_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_aircraft_country_id ON aircraft(country_id);
CREATE INDEX IF NOT EXISTS idx_aircraft_velocity ON aircraft(velocity);
CREATE INDEX IF NOT EXISTS idx_aircraft_callsign ON aircraft(callsign);
"""


@contextmanager
def get_connection() -> Iterator[Any]:
    """Открывает соединение, фиксирует транзакцию и гарантированно закрывает его."""
    load_dotenv()
    connection = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "aircraft_tracker"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
    )
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def create_tables() -> None:
    """Создаёт таблицы стран и воздушных судов, если их ещё нет."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(SCHEMA_SQL)


def save_country(name: str, bounds: tuple[float, float, float, float]) -> int:
    """Добавляет страну или обновляет её географические границы."""
    south, north, west, east = bounds
    query = """
        INSERT INTO countries
            (name, min_latitude, max_latitude, min_longitude, max_longitude)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (name) DO UPDATE SET
            min_latitude = EXCLUDED.min_latitude,
            max_latitude = EXCLUDED.max_latitude,
            min_longitude = EXCLUDED.min_longitude,
            max_longitude = EXCLUDED.max_longitude,
            updated_at = CURRENT_TIMESTAMP
        RETURNING id;
    """
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, (name, south, north, west, east))
            return cursor.fetchone()[0]


def _state_to_row(state: list[Any] | tuple[Any, ...], country_id: int) -> tuple | None:
    """Преобразует StateVector OpenSky в строку таблицы aircraft."""
    if not isinstance(state, (list, tuple)) or len(state) < 11:
        return None

    values = list(state) + [None] * (17 - len(state))
    icao24 = values[0]
    on_ground = values[8]

    # Для курсовой сохраняются только самолёты в воздухе с известной позицией.
    if not icao24 or on_ground is not False:
        return None
    if values[5] is None or values[6] is None:
        return None

    return (
        str(icao24).strip().lower(),
        (values[1] or "").strip() or None,
        values[2],
        values[3],
        values[4],
        values[5],
        values[6],
        values[7],
        on_ground,
        values[9],
        values[10],
        values[11],
        values[13],
        values[14],
        values[15],
        values[16],
        country_id,
    )


def save_aircraft(states: list[list[Any]], country_id: int) -> int:
    """Сохраняет самолёты и обновляет существующие записи по ICAO24."""
    rows = [
        row for row in (_state_to_row(state, country_id) for state in states)
        if row is not None
    ]
    if not rows:
        return 0

    query = """
        INSERT INTO aircraft (
            icao24, callsign, origin_country, time_position, last_contact,
            longitude, latitude, baro_altitude, on_ground, velocity,
            true_track, vertical_rate, geo_altitude, squawk, spi,
            position_source, country_id
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s, %s, %s
        )
        ON CONFLICT (icao24) DO UPDATE SET
            callsign = EXCLUDED.callsign,
            origin_country = EXCLUDED.origin_country,
            time_position = EXCLUDED.time_position,
            last_contact = EXCLUDED.last_contact,
            longitude = EXCLUDED.longitude,
            latitude = EXCLUDED.latitude,
            baro_altitude = EXCLUDED.baro_altitude,
            on_ground = EXCLUDED.on_ground,
            velocity = EXCLUDED.velocity,
            true_track = EXCLUDED.true_track,
            vertical_rate = EXCLUDED.vertical_rate,
            geo_altitude = EXCLUDED.geo_altitude,
            squawk = EXCLUDED.squawk,
            spi = EXCLUDED.spi,
            position_source = EXCLUDED.position_source,
            country_id = EXCLUDED.country_id,
            fetched_at = CURRENT_TIMESTAMP;
    """
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(query, rows)
    return len(rows)
