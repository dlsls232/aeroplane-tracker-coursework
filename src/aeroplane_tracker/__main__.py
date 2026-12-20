"""Запуск приложения."""

from .database import create_tables
from .db_cli import user_interaction


if __name__ == "__main__":
    create_tables()
    user_interaction()
