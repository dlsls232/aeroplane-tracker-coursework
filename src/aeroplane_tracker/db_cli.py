"""Консольное меню для загрузки данных и запросов к PostgreSQL."""

from .collector import collect_data
from .db_manager import DBManager


def user_interaction() -> None:
    """Запускает меню работы с базой данных."""
    manager = DBManager()

    while True:
        print("\n=== Мониторинг воздушных судов ===")
        print("1. Загрузить данные по 10 странам")
        print("2. Количество самолётов по странам")
        print("3. Показать все воздушные суда")
        print("4. Средняя скорость")
        print("5. Самолёты быстрее средней скорости")
        print("6. Поиск по позывному")
        print("0. Выход")

        try:
            choice = input("Выберите действие: ").strip()

            if choice == "1":
                results = collect_data()
                successful = sum(item["status"] == "ok" for item in results)
                print(f"Обработано стран: {successful} из {len(results)}")
            elif choice == "2":
                for row in manager.get_countries_and_aeroplanes_count():
                    print(f"{row['country']}: {row['aeroplanes_count']}")
            elif choice == "3":
                print_rows(manager.get_all_aeroplanes())
            elif choice == "4":
                average = manager.get_avg_speed()
                if average is None:
                    print("В базе пока нет данных о скорости.")
                else:
                    print(f"Средняя скорость: {average:.2f} м/с")
            elif choice == "5":
                print_rows(manager.get_aeroplanes_with_higher_speed())
            elif choice == "6":
                keyword = input("Введите часть позывного (например, ACA): ").strip()
                print_rows(manager.get_aeroplanes_with_keyword(keyword))
            elif choice == "0":
                print("Работа завершена.")
                break
            else:
                print("Такого пункта нет. Выберите число от 0 до 6.")
        except (ValueError, EOFError, KeyboardInterrupt) as error:
            if isinstance(error, (EOFError, KeyboardInterrupt)):
                print("\nРабота завершена.")
                break
            print(f"Ошибка ввода: {error}")
        except Exception as error:
            print(f"Не удалось выполнить операцию: {error}")


def print_rows(rows: list[dict]) -> None:
    """Выводит строки результата запроса."""
    if not rows:
        print("Подходящие записи не найдены.")
        return
    for row in rows:
        print(" | ".join(f"{key}: {value}" for key, value in row.items()))
    print(f"Всего записей: {len(rows)}")
