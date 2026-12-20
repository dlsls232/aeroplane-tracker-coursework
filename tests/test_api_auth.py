from aeroplane_tracker.api import AeroplaneAPI


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self):
        self.headers = {}
        self.responses = [FakeResponse({}, 401), FakeResponse({"states": []})]
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self.responses.pop(0)


class FakeTokenManager:
    def __init__(self):
        self.refreshes = []

    def get_token(self, force_refresh=False):
        self.refreshes.append(force_refresh)
        return "fresh-token" if force_refresh else "first-token"


def test_api_refreshes_token_after_unauthorized_response():
    session = FakeSession()
    token_manager = FakeTokenManager()
    api = AeroplaneAPI(session=session, token_manager=token_manager)

    assert api.get_aircraft_states((1, 2, 3, 4)) == {"states": [], "time": None}
    assert token_manager.refreshes == [False, True]
    assert session.calls[0][1]["headers"]["Authorization"] == "Bearer first-token"
    assert session.calls[1][1]["headers"]["Authorization"] == "Bearer fresh-token"
