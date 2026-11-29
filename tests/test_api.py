import requests
import pytest
from aeroplane_tracker.api import AeroplaneAPI
from aeroplane_tracker.exceptions import CountryNotFoundError, APIError

class Response:
    def __init__(self, payload, status=200):
        self.payload, self.status = payload, status
    def raise_for_status(self):
        if self.status >= 400:
            raise requests.HTTPError("HTTP error")
    def json(self):
        return self.payload

class FakeSession:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.headers = {}
        self.calls = []
    def get(self, url, params=None, timeout=None):
        self.calls.append((url, params, timeout))
        return next(self.responses)

def test_nominatim_bounds():
    session = FakeSession([Response([{"boundingbox": ["41.4", "83.2", "-141", "-52.3"]}])])
    assert AeroplaneAPI(session=session).get_country_bounds("Canada") == (41.4, 83.2, -141.0, -52.3)

def test_country_not_found():
    with pytest.raises(CountryNotFoundError):
        AeroplaneAPI(session=FakeSession([Response([])])).get_country_bounds("NoSuchCountry")

def test_opensky_states():
    api = AeroplaneAPI(session=FakeSession([Response({"states": [["x"]], "time": 123})]))
    assert api.get_aircraft_states((1, 2, 3, 4))["states"] == [["x"]]

def test_api_http_error():
    with pytest.raises(APIError):
        AeroplaneAPI(session=FakeSession([Response({}, status=500)])).get_aircraft_states((1, 2, 3, 4))

def test_nominatim_invalid_payload():
    with pytest.raises(APIError):
        AeroplaneAPI(session=FakeSession([Response({"bad": "shape"})])).get_country_bounds("Canada")

def test_nominatim_invalid_bounds():
    with pytest.raises(APIError):
        AeroplaneAPI(session=FakeSession([Response([{"boundingbox": ["95", "96", "0", "1"]}])])).get_country_bounds("Canada")

def test_opensky_rejects_non_list_states():
    with pytest.raises(APIError):
        AeroplaneAPI(session=FakeSession([Response({"states": "not a list"})])).get_aircraft_states((1, 2, 3, 4))

def test_opensky_rejects_invalid_bounds_before_request():
    session = FakeSession([])
    with pytest.raises(ValueError):
        AeroplaneAPI(session=session).get_aircraft_states((91, 92, 3, 4))
    assert session.calls == []

def test_empty_states_are_valid():
    api = AeroplaneAPI(session=FakeSession([Response({"states": None, "time": 123})]))
    assert api.get_aircraft_states((1, 2, 3, 4)) == {"states": [], "time": 123}

def test_get_aeroplanes_uses_country_bounds_and_converts_states():
    state = ["abc123", "CALL", "Canada", 1, 1, -100.0, 50.0, 9000.0, False, 220.0, 180.0, 0.0, None, 9100.0]
    api = AeroplaneAPI(session=FakeSession([Response([{"boundingbox": ["41.4", "83.2", "-141", "-52.3"]}]), Response({"states": [state]})]))
    planes = api.get_aeroplanes("Canada")
    assert len(planes) == 1 and planes[0].icao24 == "abc123"

def test_timeout_must_be_positive():
    with pytest.raises(ValueError):
        AeroplaneAPI(timeout=0)

def test_country_bounds_are_cached():
    session = FakeSession([Response([{"boundingbox": ["1", "2", "3", "4"]}])])
    api = AeroplaneAPI(session=session)
    assert api.get_country_bounds("Canada") == (1.0, 2.0, 3.0, 4.0)
    assert api.get_country_bounds(" canada ") == (1.0, 2.0, 3.0, 4.0)
    assert len(session.calls) == 1

@pytest.mark.parametrize("status", [400, 403, 429, 500])
def test_opensky_http_status_errors_are_wrapped(status):
    with pytest.raises(APIError):
        AeroplaneAPI(session=FakeSession([Response({}, status=status)])).get_aircraft_states((1, 2, 3, 4))

@pytest.mark.parametrize("status", [400, 403, 429, 500])
def test_nominatim_http_status_errors_are_wrapped(status):
    with pytest.raises(APIError):
        AeroplaneAPI(session=FakeSession([Response({}, status=status)])).get_country_bounds("Canada")

def test_opensky_timeout_is_wrapped():
    class TimeoutSession(FakeSession):
        def get(self, url, params=None, timeout=None):
            raise requests.Timeout("request timed out")
    with pytest.raises(APIError, match="OpenSky"):
        AeroplaneAPI(session=TimeoutSession([])).get_aircraft_states((1, 2, 3, 4))

def test_nominatim_timeout_is_wrapped():
    class TimeoutSession(FakeSession):
        def get(self, url, params=None, timeout=None):
            raise requests.Timeout("request timed out")
    with pytest.raises(APIError, match="координаты страны"):
        AeroplaneAPI(session=TimeoutSession([])).get_country_bounds("Canada")
