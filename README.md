# Aeroplane Tracker

Учебный проект на Python для получения данных о воздушных судах, находящихся в воздухе, и сохранения информации в PostgreSQL.

## Возможности

- Получение географических границ десяти стран через Nominatim.
- Получение текущих состояний самолётов через OpenSky Network REST API.
- Поддержка OAuth2 OpenSky (анонимный режим доступен с ограниченными лимитами).
- Сохранение стран и воздушных судов в PostgreSQL.
- Обновление записи самолёта по уникальному ICAO24 без создания дубликатов.
- Класс DBManager с пятью методами из задания.
- Автоматические тесты с подменёнными HTTP-ответами и тестовыми объектами PostgreSQL.

## Страны для мониторинга

Germany, France, Poland, Austria, Italy, Spain, Netherlands, Belgium, Switzerland и Czechia.

## Структура проекта

```text
.
├── src/aeroplane_tracker/
│   ├── abstract.py
│   ├── api.py
│   ├── auth.py
│   ├── cli.py
│   ├── collector.py
│   ├── database.py
│   ├── db_cli.py
│   ├── db_manager.py
│   ├── exceptions.py
│   ├── models.py
│   ├── services.py
│   └── storage.py
├── tests/
├── docs/POSTGRESQL_SCHEMA.md
├── .env.example
├── requirements.txt
├── requirements-dev.txt
└── pyproject.toml
```

## Установка на Windows

Требуется Python 3.10+ и установленный PostgreSQL.

Откройте PowerShell в папке проекта и выполните команды по очереди:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install -e .
```

Создайте базу данных в PostgreSQL:

```sql
CREATE DATABASE aircraft_tracker;
```

Скопируйте .env.example в .env и укажите параметры подключения:

```powershell
Copy-Item .env.example .env
```

Измените DB_HOST, DB_PORT, DB_NAME, DB_USER и DB_PASSWORD. Файл .env не добавляется в Git.

## OpenSky OAuth2

Для более стабильного доступа создайте API Client в личном кабинете OpenSky и заполните в .env переменные OPENSKY_CLIENT_ID и OPENSKY_CLIENT_SECRET. Приложение само получает и обновляет OAuth2-токен.

Если эти переменные не заполнены, используется анонимный доступ OpenSky с меньшими лимитами. Basic Authentication больше не поддерживается.

## Запуск

```powershell
python -m aeroplane_tracker
```

При первом запуске приложение создаёт таблицы countries и aircraft. В меню выберите пункт 1, чтобы загрузить данные по десяти странам.

## Класс DBManager

Класс находится в src/aeroplane_tracker/db_manager.py и использует библиотеку psycopg2.

- get_countries_and_aeroplanes_count() — список стран и количество самолётов в их сохранённых географических областях. Используется LEFT JOIN, поэтому страны без самолётов тоже выводятся.
- get_all_aeroplanes() — все сохранённые воздушные суда и основные поля OpenSky.
- get_avg_speed() — средняя скорость в метрах в секунду.
- get_aeroplanes_with_higher_speed() — самолёты со скоростью выше средней.
- get_aeroplanes_with_keyword(keyword) — поиск по части позывного без учёта регистра, например ACA.

Пример использования:

```python
from aeroplane_tracker.db_manager import DBManager

manager = DBManager()

print(manager.get_countries_and_aeroplanes_count())
print(manager.get_all_aeroplanes())
print(manager.get_avg_speed())
print(manager.get_aeroplanes_with_higher_speed())
print(manager.get_aeroplanes_with_keyword('ACA'))
```

## Тестирование

```powershell
pytest
```

HTML-отчёт покрытия:

```powershell
pytest --cov=aeroplane_tracker --cov-report=term-missing --cov-report=html
```

Отчёт будет находиться в htmlcov/index.html. Тесты не требуют реального подключения к PostgreSQL и не отправляют запросы во внешние API.

## Важные замечания

- Nominatim возвращает bounding box — прямоугольную область, а не точный административный полигон. Поэтому выборка может включать часть соседних территорий.
- Для соблюдения правил Nominatim клиент выдерживает паузу не менее одной секунды между запросами геокодера и указывает собственный User-Agent.
- OpenSky возвращает наблюдаемые состояния, а не гарантированно все самолёты в небе. Доступность и лимиты зависят от режима доступа.
- В базу сохраняются только состояния, у которых on_ground = false и известны координаты.
- Скорость указана в м/с, высота — в метрах.
- Один ICAO24 хранится одной записью. Если самолёт повторно найден при обработке другой страны, запись обновляется и получает последнюю обработанную страну.
- Для географической выборки используется прямоугольник Nominatim; это учебное приближение, а не точная проверка пересечения с границей страны.

## Документация

- [OpenSky REST API](https://openskynetwork.github.io/opensky-api/rest.html)
- [Nominatim API](https://nominatim.org/release-docs/latest/api/Overview/)
- [Nominatim Usage Policy](https://operations.osmfoundation.org/policies/nominatim/)
- [PostgreSQL Schema](docs/POSTGRESQL_SCHEMA.md)
