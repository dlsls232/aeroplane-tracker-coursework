"""Система сбора и хранения данных о воздушных судах."""

from .api import AeroplaneAPI
from .models import Aeroplane

__all__ = ["Aeroplane", "AeroplaneAPI"]
