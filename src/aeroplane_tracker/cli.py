"""Русскоязычный консольный интерфейс приложения."""

from .api import AeroplaneAPI
from .exceptions import AeroplaneTrackerError
from .services import filter_by_registration_country, format_aeroplane, top_by_altitude
from .storage import JSONSaver


def user_interaction(api: AeroplaneAPI | None = None, saver: JSONSaver | None = None) -> None:
    """Запустить меню. API и хранилище можно передать извне для тестирования."""
    api_client = api if api is not None else AeroplaneAPI()
    storage = saver if saver is not None else JSONSaver()
    while True:
        print("\n=== Мониторинг воздушных судов ===")
        print("1. Загрузить самолёты по стране и сохранить")
        print("2. Показать топ N по высоте")
        print("3. Фильтр по стране регистрации")
        print("4. Показать все сохранённые записи")
        print("5. Удалить самолёт по ICAO24")
        print("0. Выход")
        try:
            choice = input("Выберите действие: ").strip()
            if choice == "1":
                country = input("Введите страну (например, Canada): ").strip()
                planes = api_client.get_aeroplanes(country)
                if not planes:
                    print("В заданных географических границах воздушные суда не найдены.")
                    continue
                storage.add_many(planes)
                print(f"Получено и сохранено записей: {len(planes)}")
            elif choice == "2":
                number = int(input("Сколько самолётов показать? ").strip())
                print_planes(top_by_altitude(storage.get_aeroplanes(), number))
            elif choice == "3":
                country = input("Страна регистрации (как в OpenSky, например, Canada): ").strip()
                print_planes(filter_by_registration_country(storage.get_aeroplanes(), country))
            elif choice == "4":
                print_planes(storage.get_aeroplanes())
            elif choice == "5":
                icao = input("ICAO24 для удаления: ").strip()
                print("Удалено." if storage.delete_aeroplane(icao) else "Запись не найдена.")
            elif choice == "0":
                print("Работа завершена.")
                break
            else:
                print("Неизвестный пункт меню. Введите число от 0 до 5.")
        except ValueError as exc:
            print(f"Некорректный ввод: {exc}")
        except AeroplaneTrackerError as exc:
            print(f"Ошибка приложения: {exc}")
        except (KeyboardInterrupt, EOFError):
            print("\nРабота завершена пользователем.")
            break


def print_planes(planes: list) -> None:
    if not planes:
        print("Подходящие воздушные суда не найдены.")
        return
    print("-" * 125)
    for plane in planes:
        print(format_aeroplane(plane))
    print(f"Всего: {len(planes)}")
