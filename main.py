import json
import __main__

from OOP_6_updated import (
    MembershipType,
    MembershipStatus,
    Membership,
    BasicMembership,
    PremiumMembership,
    MembershipDiscount,
    ActiveMembershipIterator,
    MembershipManager,
)


# Сумісність зі старими Pickle-файлами, створеними в лабораторній роботі 6.
# Раніше класи зберігалися під іменем модуля __main__.
for class_name in (
    "MembershipType",
    "MembershipStatus",
    "Membership",
    "BasicMembership",
    "PremiumMembership",
    "MembershipDiscount",
    "ActiveMembershipIterator",
    "MembershipManager",
):
    setattr(__main__, class_name, globals()[class_name])


DEFAULT_CONFIG = {
    "club_name": "Спортивний клуб",
    "page_size": 3,
    "basic_discount": 5,
    "premium_discount": 10,
    "timeout": 1,
    "data_file": "memberships.pkl",
    "csv_file": "memberships.csv",
}


def load_configuration():
    """Завантажує налаштування з JSON або використовує значення за замовчуванням."""
    try:
        loaded_config = MembershipManager.load_config("config.json")
        config = DEFAULT_CONFIG.copy()
        config.update(loaded_config)
        return config
    except FileNotFoundError:
        print("[JSON] Файл config.json не знайдено. Використано стандартні налаштування.")
    except json.JSONDecodeError as error:
        print(f"[JSON] Помилка читання config.json: {error}")
        print("[JSON] Використано стандартні налаштування.")

    return DEFAULT_CONFIG.copy()


def show_menu():
    print("\n" + "=" * 50)
    print("       СИСТЕМА УПРАВЛІННЯ СПОРТИВНИМ КЛУБОМ")
    print("=" * 50)
    print("1. Показати всі абонементи")
    print("2. Додати новий абонемент")
    print("3. Зберегти стан системи")
    print("4. Експортувати звіт у CSV")
    print("0. Вийти з програми")
    print("=" * 50)


def add_membership(manager, config):
    print("\nОберіть тип абонемента:")
    print("1. Базовий")
    print("2. Преміум")

    membership_choice = input("Ваш вибір: ").strip()

    match membership_choice:
        case "1":
            membership_class = BasicMembership
            title = "Базовий"
        case "2":
            membership_class = PremiumMembership
            title = "Преміум"
        case _:
            print("[ПОМИЛКА] Невідомий тип абонемента.")
            return

    print(f"\n--- Створення абонемента: {title} ---")
    price = float(input("Введіть ціну абонемента (грн): "))
    days = int(input("Введіть термін дії (днів): "))
    timeout = float(config.get("timeout", 1))

    membership = membership_class(price, days, timeout)
    manager.add_membership(membership)


def run():
    print("=== ЗАПУСК СИСТЕМИ УПРАВЛІННЯ СПОРТИВНИМ КЛУБОМ ===")

    config = load_configuration()
    print(f"Клуб: {config['club_name']}")

    data_file = config.get("data_file", "memberships.pkl")
    manager = MembershipManager.load_state(data_file, config)

    while True:
        show_menu()

        try:
            choice = input("Оберіть дію: ").strip()

            match choice:
                case "1":
                    manager.show_all()

                case "2":
                    add_membership(manager, config)

                case "3":
                    manager.save_state(data_file)

                case "4":
                    csv_file = config.get("csv_file", "memberships.csv")
                    manager.export_to_csv(csv_file)

                case "0":
                    manager.save_state(data_file)
                    print("[ВИХІД] Стан системи автоматично збережено.")
                    print("Дякуємо за користування програмою!")
                    break

                case _:
                    print("[ПОМИЛКА] Невідома команда. Оберіть пункт від 0 до 4.")

        except ValueError as error:
            print(f"[ПОМИЛКА ВВЕДЕННЯ] {error}")
            print("Перевірте введені дані. Програма повертається до головного меню.")

        except (TypeError, OSError) as error:
            print(f"[ПОМИЛКА ВИКОНАННЯ] {error}")
            print("Програма продовжує роботу. Спробуйте іншу команду.")

        except Exception as error:
            print(f"[ПОМИЛКА] Не вдалося виконати команду: {error}")
            print("Програма продовжує роботу. Повернення до головного меню.")


if __name__ == "__main__":
    run()
