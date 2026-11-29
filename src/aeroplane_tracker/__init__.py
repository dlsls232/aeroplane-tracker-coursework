"""Система сбора и хранения данных о воздушных судах."""
from .models import Aeroplane
from .api import AeroplaneAPI
from .storage import JSONSaver

__all__ = ["Aeroplane", "AeroplaneAPI", "JSONSaver"]
