# Aeroplane Tracker

Курсовой проект на Python для получения информации о воздушных судах в воздушном пространстве выбранной страны.

## Возможности

- Получение координатных границ страны через Nominatim.
- Получение списка воздушных судов в этих границах через OpenSky.
- Преобразование ответа API в объекты класса `Aeroplane`.
- Проверка данных и сравнение самолётов по высоте и скорости.
- Сохранение, чтение, фильтрация и удаление записей в JSON-файле.
- Консольное меню для загрузки данных, вывода топа по высоте и фильтрации по стране регистрации.

## Структура проекта

```text
.
├── src/
│   └── aeroplane_tracker/
│       ├── abstract.py
│       ├── api.py
│       ├── cli.py
│       ├── exceptions.py
│       ├── models.py
│       ├── services.py
│       └── storage.py
├── tests/
├── requirements.txt
├── requirements-dev.txt
└── pyproject.toml
```

## Установка

Требуется Python 3.10 или новее.

Windows (PowerShell):

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

## Запуск

```bash
python -m aeroplane_tracker
```

При сохранении данных программа создаёт файл `data/aeroplanes.json`.

## Тестирование

```bash
pytest
```

Тесты проверяют работу API-клиента с тестовыми ответами, модель самолёта, консольные функции и JSON-хранилище. Для запуска тестов не требуется обращаться к реальным API.

## Используемые API

- [Nominatim](https://nominatim.openstreetmap.org/)
- [OpenSky Network](https://openskynetwork.org/)

