"""Клиенты геокодера Nominatim и сервиса OpenSky Network."""

from math import isfinite
from typing import Any
import os

from dotenv import load_dotenv

import requests
import time
from requests import Session

from .abstract import BaseAPI
from .auth import OpenSkyTokenManager
from .exceptions import APIError, CountryNotFoundError
from .models import Aeroplane


class AeroplaneAPI(BaseAPI):
    """Получает географические границы и состояния воздушных судов."""

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OPENSKY_URL = "https://opensky-network.org/api/states/all"

    def __init__(self, session: Session | None = None, timeout: int = 20,
                 user_agent: str = "AeroplaneTrackerCoursework/1.0 (educational project)",
                 token_manager: OpenSkyTokenManager | None = None) -> None:
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
            raise ValueError("Тайм-аут должен быть положительным числом")
        if not isinstance(user_agent, str) or not user_agent.strip():
            raise ValueError("User-Agent не должен быть пустым")
        self.session = session if session is not None else requests.Session()
        self.timeout = timeout
        load_dotenv()
        client_id = os.getenv('OPENSKY_CLIENT_ID')
        client_secret = os.getenv('OPENSKY_CLIENT_SECRET')
        self.token_manager = token_manager
        if self.token_manager is None and client_id and client_secret:
            self.token_manager = OpenSkyTokenManager(
                client_id, client_secret, session=self.session, timeout=timeout
            )
        self._country_bounds_cache: dict[str, tuple[float, float, float, float]] = {}
        self._last_nominatim_request = 0.0
        self.session.headers.update({"User-Agent": user_agent, "Accept": "application/json"})

    @staticmethod
    def _validate_bounds(bounds: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
        if not isinstance(bounds, (tuple, list)) or len(bounds) != 4:
            raise ValueError("Границы должны содержать south, north, west, east")
        try:
            south, north, west, east = (float(value) for value in bounds)
        except (TypeError, ValueError) as exc:
            raise ValueError("Границы должны быть числами") from exc
        if not all(isfinite(value) for value in (south, north, west, east)):
            raise ValueError("Границы должны быть конечными числами")
        if not (-90 <= south <= north <= 90 and -180 <= west <= east <= 180):
            raise ValueError("Некорректные географические границы")
        return south, north, west, east

    def get_country_bounds(self, country: str) -> tuple[float, float, float, float]:
        if not isinstance(country, str) or not country.strip():
            raise ValueError("Название страны не должно быть пустым")
        cache_key = country.strip().casefold()
        if cache_key in self._country_bounds_cache:
            return self._country_bounds_cache[cache_key]
        elapsed = time.monotonic() - self._last_nominatim_request
        if self._last_nominatim_request and elapsed < 1.0:
            time.sleep(1.0 - elapsed)
        self._last_nominatim_request = time.monotonic()
        try:
            response = self.session.get(self.NOMINATIM_URL,
                params={"country": country.strip(), "format": "jsonv2", "limit": 1}, timeout=self.timeout)
            response.raise_for_status()
            payload = response.json()
        except (requests.RequestException, ValueError) as exc:
            raise APIError(f"Не удалось получить координаты страны: {exc}") from exc
        if not isinstance(payload, list):
            raise APIError("Nominatim вернул ответ неожиданного формата")
        if not payload:
            raise CountryNotFoundError(f"Страна «{country}» не найдена")
        if not isinstance(payload[0], dict):
            raise APIError("Nominatim вернул некорректную запись страны")
        try:
            raw_bounds = payload[0]["boundingbox"]
            if not isinstance(raw_bounds, (list, tuple)) or len(raw_bounds) != 4:
                raise ValueError("Ожидаются четыре координаты")
            bounds = self._validate_bounds(tuple(float(value) for value in raw_bounds))
            self._country_bounds_cache[cache_key] = bounds
            return bounds
        except (KeyError, TypeError, ValueError) as exc:
            raise APIError("Nominatim вернул ответ без корректного boundingbox") from exc

    def get_aircraft_states(self, bounds: tuple[float, float, float, float]) -> dict[str, Any]:
        south, north, west, east = self._validate_bounds(bounds)
        try:
            request_args = {
                "params": {"lamin": south, "lamax": north, "lomin": west, "lomax": east},
                "timeout": self.timeout,
            }
            if self.token_manager is not None:
                request_args["headers"] = {
                    "Authorization": f"Bearer {self.token_manager.get_token()}"
                }
            response = self.session.get(self.OPENSKY_URL, **request_args)
            if self.token_manager is not None and getattr(response, "status_code", 200) == 401:
                request_args["headers"] = {
                    "Authorization": f"Bearer {self.token_manager.get_token(force_refresh=True)}"
                }
                response = self.session.get(self.OPENSKY_URL, **request_args)
            response.raise_for_status()
            payload = response.json()
        except (requests.RequestException, ValueError) as exc:
            raise APIError(f"Не удалось получить данные OpenSky: {exc}") from exc
        if not isinstance(payload, dict):
            raise APIError("OpenSky вернул ответ неожиданного формата")
        states = payload.get("states")
        if states is None:
            states = []
        if not isinstance(states, list):
            raise APIError("Поле states имеет неверный формат")
        if any(not isinstance(state, (list, tuple)) for state in states):
            raise APIError("OpenSky вернул некорректную запись воздушного судна")
        return {"states": states, "time": payload.get("time")}

    def get_aeroplanes(self, country: str) -> list[Aeroplane]:
        """Получить и преобразовать воздушные суда в границах страны."""
        bounds = self.get_country_bounds(country)
        payload = self.get_aircraft_states(bounds)
        return Aeroplane.cast_to_object_list(payload["states"])
