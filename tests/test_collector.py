from aeroplane_tracker import collector


class FakeAPI:
    def __init__(self):
        self.bounds_calls = []
        self.state_calls = []

    def get_country_bounds(self, country):
        self.bounds_calls.append(country)
        return (1.0, 2.0, 3.0, 4.0)

    def get_aircraft_states(self, bounds):
        self.state_calls.append(bounds)
        return {"states": [["abc123"]], "time": 123}


def test_collect_data_saves_country_and_aircraft(monkeypatch):
    calls = []
    monkeypatch.setattr(collector.database, "create_tables", lambda: calls.append("tables"))
    monkeypatch.setattr(collector.database, "save_country", lambda name, bounds: 5)
    monkeypatch.setattr(collector.database, "save_aircraft", lambda states, country_id: 3)
    api = FakeAPI()

    result = collector.collect_data(("Germany",), api)

    assert calls == ["tables"]
    assert api.bounds_calls == ["Germany"]
    assert result == [{"country": "Germany", "saved": 3, "status": "ok"}]


def test_collect_data_continues_after_country_error(monkeypatch):
    monkeypatch.setattr(collector.database, "create_tables", lambda: None)
    monkeypatch.setattr(collector.database, "save_country", lambda name, bounds: 5)
    monkeypatch.setattr(
        collector.database,
        "save_aircraft",
        lambda states, country_id: (_ for _ in ()).throw(ValueError("bad data")),
    )

    result = collector.collect_data(("Germany",), FakeAPI())

    assert result[0]["status"] == "error"
