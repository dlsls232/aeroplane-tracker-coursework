# Aeroplane Tracker — мониторинг воздушных судов

Курсовой Python-проект для получения, проверки, обработки и хранения сведений о воздушных судах. Для географических границ используется Nominatim (OpenStreetMap), для состояний самолётов — OpenSky Network REST API. Данные преобразуются в объекты `Aeroplane` и сохраняются в JSON.

## Возможности

- Поиск границ страны (bounding box) через Nominatim.
- Запрос наблюдаемых состояний воздушных судов из OpenSky.
- Валидация координат, высоты, скорости и статуса на земле.
- Сравнение объектов по высоте и скорости.
- JSON-хранилище с уникальностью по ICAO24, фильтрацией, пакетным сохранением и удалением.
- Консольное меню на русском языке.

## Структура

- `src/aeroplane_tracker/` — исходный код приложения.
- `tests/` — автоматические тесты (включены в итоговый комплект проекта).
- `docs/` — отчёты и архитектурная документация (включены в итоговый комплект проекта).

## Требования

Python 3.10 или новее.

## Установка и запуск

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
pip install -e .
python -m aeroplane_tracker
```

При первом сохранении приложение создаёт `data/aeroplanes.json`.

## Тестирование

```bash
pytest
```

Тесты используют mock HTTP-ответы; живые запросы к внешним API для тестирования не требуются. Результат последнего локального прогона подготовленного комплекта: 66 тестов пройдены, покрытие — 90,36% (Python 3.13.5, Linux).

## Документы и отчёты

- [Пояснительная записка (Markdown)](docs/COURSEWORK_REPORT.md)
- [Архитектура проекта](docs/ARCHITECTURE.md)
- [Отчёт о тестировании](docs/TEST_REPORT.md)
- [Сводка покрытия (HTML)](docs/COVERAGE_SUMMARY.html)

Оригинальные PDF/DOCX и полный интерактивный HTML-отчёт покрытия присутствуют в проверенном архиве проекта, но пока не размещены отдельными файлами в этом репозитории.

## Внешние сервисы

- [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html)
- [Nominatim Search API](https://nominatim.org/release-docs/latest/api/Search/)
- [Nominatim Usage Policy](https://operations.osmfoundation.org/policies/nominatim/)

Nominatim и OpenSky являются внешними сервисами: доступность, лимиты и правила аутентификации определяются их актуальными условиями. Интеграция проверялась автоматическими тестами с поддельными HTTP-ответами; живой сетевой запрос при подготовке проекта не выполнялся.
