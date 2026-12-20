"""OAuth2-аутентификация для OpenSky Network."""

import time

import requests
from requests import Session

from .exceptions import APIError


class OpenSkyTokenManager:
    """Получает и обновляет OAuth2 access token OpenSky."""

    TOKEN_URL = (
        "https://auth.opensky-network.org/auth/realms/opensky-network/"
        "protocol/openid-connect/token"
    )

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        session: Session | None = None,
        timeout: int = 20,
    ) -> None:
        """Сохраняет API-данные и HTTP-сессию."""
        if not client_id or not client_secret:
            raise ValueError("Для OAuth2 нужны client_id и client_secret")
        self.client_id = client_id
        self.client_secret = client_secret
        self.session = session or requests.Session()
        self.timeout = timeout
        self._token: str | None = None
        self._expires_at = 0.0

    def get_token(self, force_refresh: bool = False) -> str:
        """Возвращает действующий токен или получает новый."""
        if not force_refresh and self._token and time.monotonic() < self._expires_at:
            return self._token

        try:
            response = self.session.post(
                self.TOKEN_URL,
                data={
                    "grant_type": "client_credentials",
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            payload = response.json()
            token = payload["access_token"]
            expires_in = int(payload.get("expires_in", 1800))
            if not isinstance(token, str) or not token:
                raise ValueError("Пустой access_token")
        except (requests.RequestException, KeyError, TypeError, ValueError) as exc:
            raise APIError(f"Не удалось получить токен OpenSky: {exc}") from exc

        self._token = token
        self._expires_at = time.monotonic() + max(expires_in - 60, 1)
        return token
