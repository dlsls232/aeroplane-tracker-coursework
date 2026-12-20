from contextlib import contextmanager

from aeroplane_tracker import database


class FakeCursor:
    def __init__(self):
        self.executed = []
        self.rows = [(7,)]

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, query, params=None):
        self.executed.append((query, params))

    def executemany(self, query, rows):
        self.executed.append((query, list(rows)))

    def fetchone(self):
        return self.rows[0]


class FakeConnection:
    def __init__(self):
        self.fake_cursor = FakeCursor()
        self.committed = False
        self.rolled_back = False
        self.closed = False

    def cursor(self, *args, **kwargs):
        return self.fake_cursor

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def close(self):
        self.closed = True


def patch_connection(monkeypatch, connection):
    @contextmanager
    def fake_get_connection():
        yield connection
    monkeypatch.setattr(database, "get_connection", fake_get_connection)


def sample_state():
    return [
        "abc123", "ACA123 ", "Canada", 100, 101, -73.5, 45.4, 10000.0,
        False, 220.0, 180.0, 0.5, None, 10100.0, "1234", False, 0,
    ]


def test_create_tables_executes_schema(monkeypatch):
    connection = FakeConnection()
    patch_connection(monkeypatch, connection)

    database.create_tables()

    assert "CREATE TABLE IF NOT EXISTS countries" in connection.fake_cursor.executed[0][0]
    assert connection.committed is False  # commit выполняет владелец контекстного менеджера


def test_save_country_returns_id(monkeypatch):
    connection = FakeConnection()
    patch_connection(monkeypatch, connection)

    result = database.save_country("Canada", (41.0, 83.0, -141.0, -52.0))

    assert result == 7
    query, params = connection.fake_cursor.executed[0]
    assert "ON CONFLICT (name)" in query
    assert params[0] == "Canada"


def test_state_to_row_keeps_full_opensky_data():
    row = database._state_to_row(sample_state(), 7)

    assert row[0] == "abc123"
    assert row[1] == "ACA123"
    assert row[9] == 220.0
    assert row[-1] == 7


def test_state_to_row_skips_aircraft_on_ground():
    state = sample_state()
    state[8] = True
    assert database._state_to_row(state, 7) is None


def test_state_to_row_skips_state_without_position():
    state = sample_state()
    state[5] = None
    assert database._state_to_row(state, 7) is None


def test_save_aircraft_executes_many_rows(monkeypatch):
    connection = FakeConnection()
    patch_connection(monkeypatch, connection)

    count = database.save_aircraft([sample_state()], 7)

    assert count == 1
    query, rows = connection.fake_cursor.executed[0]
    assert "ON CONFLICT (icao24)" in query
    assert len(rows) == 1


def test_save_aircraft_empty_list_does_not_open_database(monkeypatch):
    def fail():
        raise AssertionError("Соединение не должно открываться")
    monkeypatch.setattr(database, "get_connection", fail)

    assert database.save_aircraft([], 7) == 0
