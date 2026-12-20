from aeroplane_tracker.auth import OpenSkyTokenManager


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise ValueError("HTTP error")

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self):
        self.calls = []
        self.responses = [
            FakeResponse({"access_token": "token-one", "expires_in": 1800}),
            FakeResponse({"access_token": "token-two", "expires_in": 1800}),
        ]

    def post(self, url, data=None, timeout=None):
        self.calls.append((url, data, timeout))
        return self.responses.pop(0)


def test_token_manager_caches_token_and_can_refresh():
    session = FakeSession()
    manager = OpenSkyTokenManager("client-id", "client-secret", session)

    assert manager.get_token() == "token-one"
    assert manager.get_token() == "token-one"
    assert len(session.calls) == 1

    assert manager.get_token(force_refresh=True) == "token-two"
    assert len(session.calls) == 2
    assert session.calls[0][1]["grant_type"] == "client_credentials"
    assert session.calls[0][1]["client_id"] == "client-id"
