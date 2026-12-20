from contextlib import contextmanager

import pytest

from aeroplane_tracker import database
from aeroplane_tracker.db_manager import DBManager


class FakeCursor:
    def __init__(self, rows=None, one=None):
        self.rows = rows or []
        self.one = one
        self.query = None
        self.params = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, query, params=None):
        self.query = query
        self.params = params

    def fetchall(self):
        return self.rows

    def fetchone(self):
        return self.one


class FakeConnection:
    def __init__(self, cursor):
        self.fake_cursor = cursor

    def cursor(self, *args, **kwargs):
        return self.fake_cursor


def set_cursor(monkeypatch, cursor):
    @contextmanager
    def fake_connection():
        yield FakeConnection(cursor)
    monkeypatch.setattr(database, "get_connection", fake_connection)


def test_get_countries_and_aeroplanes_count_uses_left_join(monkeypatch):
    cursor = FakeCursor(rows=[{"country": "Germany", "aeroplanes_count": 4}])
    set_cursor(monkeypatch, cursor)

    result = DBManager().get_countries_and_aeroplanes_count()

    assert result[0]["aeroplanes_count"] == 4
    assert "LEFT JOIN aircraft" in cursor.query
    assert "GROUP BY" in cursor.query


def test_get_all_aeroplanes_returns_rows(monkeypatch):
    cursor = FakeCursor(rows=[{"icao24": "abc123", "callsign": "ACA123"}])
    set_cursor(monkeypatch, cursor)

    result = DBManager().get_all_aeroplanes()

    assert result[0]["icao24"] == "abc123"
    assert "origin_country" in cursor.query
    assert "velocity" in cursor.query


def test_get_avg_speed_returns_value(monkeypatch):
    cursor = FakeCursor(one={"average_speed": 210.5})
    set_cursor(monkeypatch, cursor)

    assert DBManager().get_avg_speed() == 210.5
    assert "AVG(velocity)" in cursor.query


def test_get_avg_speed_returns_none_for_empty_table(monkeypatch):
    cursor = FakeCursor(one={"average_speed": None})
    set_cursor(monkeypatch, cursor)

    assert DBManager().get_avg_speed() is None


def test_get_aeroplanes_with_higher_speed_uses_average_subquery(monkeypatch):
    cursor = FakeCursor(rows=[{"icao24": "abc123", "velocity": 250.0}])
    set_cursor(monkeypatch, cursor)

    result = DBManager().get_aeroplanes_with_higher_speed()

    assert result[0]["velocity"] == 250.0
    assert "SELECT AVG(velocity)" in cursor.query


def test_get_aeroplanes_with_keyword_uses_parameter(monkeypatch):
    cursor = FakeCursor(rows=[{"callsign": "ACA123"}])
    set_cursor(monkeypatch, cursor)

    result = DBManager().get_aeroplanes_with_keyword(" aca ")

    assert result[0]["callsign"] == "ACA123"
    assert cursor.params == ("%aca%",)
    assert "ILIKE %s" in cursor.query


def test_get_aeroplanes_with_keyword_rejects_empty_keyword():
    with pytest.raises(ValueError):
        DBManager().get_aeroplanes_with_keyword("   ")
