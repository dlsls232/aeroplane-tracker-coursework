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
- `tests/` — автоматические тесты.
- `docs/` — пояснительная записка и документация.

## Требования

Python 3.10 или новее.

## Установка и запуск

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install -e .
python -m aeroplane_tracker
```

При первом сохранении приложение создаёт `data/aeroplanes.json`.

## Тестирование

```bash
pytest
```

Тесты используют mock HTTP-ответы; живые запросы к внешним API для тестирования не требуются. Финальный локальный прогон подготовленного комплекта: **66 тестов пройдены**, покрытие — **90,36%** (Python 3.13.5, Linux). Порог покрытия в конфигурации — 80%.

GitHub Actions автоматически запускает тесты на Python 3.10, 3.11, 3.12 и 3.13. В успешном запуске Python 3.13 GitHub Actions публикует два артефакта (срок хранения — 30 дней): `aeroplane-tracker-submission-python-3.13` — ZIP с исходным кодом, документацией Markdown и полным HTML-отчётом покрытия; `aeroplane-tracker-coverage-python-3.13` — отдельный полный интерактивный HTML-отчёт покрытия. Скачать их можно в разделе Artifacts конкретного запуска Actions. Финальный архив также публикуется в GitHub Releases под тегом `v1.0.0`.

## Документы и отчёты

- [Пояснительная записка (PDF)](docs/COURSEWORK_REPORT.pdf)
- [Пояснительная записка (DOCX)](docs/COURSEWORK_REPORT.docx)
- [Пояснительная записка (Markdown)](docs/COURSEWORK_REPORT.md)
- [Архитектура проекта](docs/ARCHITECTURE.md)
- [Отчёт о тестировании](docs/TEST_REPORT.md)
- [Сводка покрытия (HTML)](docs/COVERAGE_SUMMARY.html)
- [Инструкция по проверке и сдаче наставнику](docs/SUBMISSION_GUIDE.md)

## Внешние сервисы

- [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html)
- [Nominatim Search API](https://nominatim.org/release-docs/latest/api/Search/)
- [Nominatim Usage Policy](https://operations.osmfoundation.org/policies/nominatim/)

Nominatim и OpenSky являются внешними сервисами: доступность, лимиты и правила аутентификации определяются их актуальными условиями. Интеграция проверялась автоматическими тестами с поддельными HTTP-ответами; живой сетевой запрос при подготовке проекта не выполнялся.
